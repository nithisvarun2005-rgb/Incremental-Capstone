from datetime import datetime
from decimal import Decimal
import inspect
import pyodbc
from dao.database_context import DatabaseContext
from dao.interfaces import IOrderService
from entity.order import Order
from exception.exceptions import (
    DeliveryTimeoutError,
    FoodExpressError,
    InvalidMenuItemError,
    InvalidOrderStatusError,
    OrderNotFoundError,
    PaymentDeclinedError,
    RestaurantAtCapacityError,
)
from util.db_connection import DBConnection


class OrderService(IOrderService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        self._db = db_context or DatabaseContext()
        if db_context is None:
            try:
                OrderService.connection = DBConnection.get_connection()
            except (RuntimeError, FileNotFoundError):
                OrderService.connection = None

    @staticmethod
    def _row_to_order(row: object) -> Order:
        order_date = getattr(row, "OrderDate", None)
        if isinstance(order_date, str) and order_date.strip():
            try:
                order_date = datetime.fromisoformat(order_date.strip())
            except ValueError:
                order_date = datetime.now()
        elif not isinstance(order_date, datetime):
            order_date = datetime.now()

        total_amount = getattr(row, "TotalAmount", Decimal("0.00"))
        if total_amount is None:
            total_amount = Decimal("0.00")
        elif not isinstance(total_amount, Decimal):
            total_amount = Decimal(str(total_amount))

        order_id = int(getattr(row, "OrderID", 0))
        customer_id = int(getattr(row, "CustomerID", 0))
        restaurant_id = int(getattr(row, "RestaurantID", 0))
        rider_id = getattr(row, "RiderID", None)
        status = str(getattr(row, "Status", None) or "PENDING")

        candidates: dict[str, object] = {
            "order_id": order_id,
            "id": order_id,
            "customer_id": customer_id,
            "customer": getattr(row, "CustomerName", None) or getattr(row, "Customer", None) or customer_id,
            "customer_name": getattr(row, "CustomerName", None) or "",
            "restaurant_id": restaurant_id,
            "restaurant": getattr(row, "RestaurantName", None) or getattr(row, "Restaurant", None) or restaurant_id,
            "rider_id": rider_id,
            "rider": rider_id,
            "order_date": order_date,
            "created_at": order_date,
            "status": status,
            "total_amount": total_amount,
            "total": total_amount,
            "amount": total_amount,
            "delivered_at": None,
        }

        sig = inspect.signature(Order.__init__)
        valid_params = {k for k in sig.parameters if k != "self"}
        kwargs = {k: v for k, v in candidates.items() if k in valid_params}
        return Order(**kwargs)

    def get_order_by_id(self, order_id: int) -> Order:
        sql = """
        SELECT OrderID, CustomerID, RestaurantID, RiderID, OrderDate, Status, TotalAmount
        FROM dbo.[Order] WHERE OrderID = ?
        """
        try:
            row = self._db.fetch_one(sql, (order_id,))
            if not row:
                raise OrderNotFoundError(f"Order #{order_id} was not found.")
            return self._row_to_order(row)
        except OrderNotFoundError:
            raise
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to retrieve order #{order_id}: {exc}") from exc

    def get_all_orders(self) -> list[Order]:
        sql = """
        SELECT OrderID, CustomerID, RestaurantID, RiderID, OrderDate, Status, TotalAmount
        FROM dbo.[Order] ORDER BY OrderID
        """
        try:
            rows = self._db.fetch_all(sql)
            return [self._row_to_order(r) for r in rows]
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to list orders: {exc}") from exc

    def create_order(self, order_data: Order) -> Order:
        sql = """
        INSERT INTO dbo.[Order] (CustomerID, RestaurantID, RiderID, OrderDate, Status, TotalAmount)
        OUTPUT INSERTED.OrderID
        VALUES (?, ?, ?, ?, ?, ?)
        """
        restaurant = getattr(order_data, "restaurant", None)
        customer_id = getattr(order_data, "customer_id", None)
        if customer_id is None:
            customer = getattr(order_data, "customer", None)
            customer_id = getattr(customer, "customer_id", None)
        restaurant_id = getattr(order_data, "restaurant_id", None)
        if restaurant_id is None and restaurant is not None:
            restaurant_id = getattr(restaurant, "restaurant_id", None)
        rider_id = getattr(order_data, "rider_id", None)
        if rider_id is None:
            rider = getattr(order_data, "rider", None)
            rider_id = getattr(rider, "rider_id", None)
        order_date = getattr(order_data, "order_date", None) or datetime.now()
        status = getattr(order_data, "status", None) or "PENDING"
        total_amount = getattr(order_data, "total_amount", None)
        if total_amount is None and hasattr(order_data, "calculate_total"):
            total_amount = order_data.calculate_total()
        if total_amount is None:
            total_amount = Decimal("0.00")

        try:
            with self._db.session() as (_, cursor):
                row = cursor.execute(
                    sql,
                    (
                        customer_id,
                        restaurant_id,
                        rider_id,
                        order_date,
                        status,
                        total_amount,
                    ),
                ).fetchone()
                if not row:
                    raise OrderNotFoundError("Order record could not be created.")
                order_data.order_id = int(row[0])
            return order_data
        except OrderNotFoundError:
            raise
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to create order: {exc}") from exc

    def add_order(self, order_data: Order) -> Order:
        return self.create_order(order_data)

    def place_order(
        self,
        order_data: Order,
        available_menu_items: list[object] | None = None,
        payment_approved: bool = True,
    ) -> Order:
        restaurant = getattr(order_data, "restaurant", None)
        rest_id = (
            getattr(restaurant, "restaurant_id", None)
            if restaurant is not None
            else getattr(order_data, "restaurant_id", None)
        )

        if restaurant is not None:
            capacity = getattr(restaurant, "capacity_per_hour", None)
            queue_size = getattr(restaurant, "current_queue_size", None)
            if capacity is not None and queue_size is not None and int(queue_size) >= int(capacity):
                raise RestaurantAtCapacityError(
                    f"Restaurant #{rest_id if rest_id is not None else 0} is at full capacity."
                )

        order_items = getattr(order_data, "items", None) or []
        if available_menu_items is not None:
            allowed_ids = {
                getattr(m, "item_id", getattr(m, "menu_item_id", getattr(m, "id", None)))
                for m in available_menu_items
            }
            for oi in order_items:
                menu_item = getattr(oi, "menu_item", oi)
                item_id = getattr(menu_item, "item_id", getattr(menu_item, "menu_item_id", getattr(menu_item, "id", None)))
                item_rest_id = getattr(menu_item, "restaurant_id", None)
                if item_id not in allowed_ids or (
                    rest_id is not None and item_rest_id is not None and int(item_rest_id) != int(rest_id)
                ):
                    raise InvalidMenuItemError(f"Menu item #{item_id} is not valid for this order.")

        if not payment_approved:
            order_data.status = "PendingPayment"
            raise PaymentDeclinedError("Payment was declined; order held.")

        return self.create_order(order_data)

    def update_order(self, order_data: Order) -> bool:
        sql = """
        UPDATE dbo.[Order]
        SET CustomerID = ?, RestaurantID = ?, RiderID = ?, OrderDate = ?, Status = ?, TotalAmount = ?
        WHERE OrderID = ?
        """
        try:
            return (
                self._db.execute_non_query(
                    sql,
                    (
                        order_data.customer_id,
                        order_data.restaurant_id,
                        order_data.rider_id,
                        order_data.order_date,
                        order_data.status,
                        order_data.total_amount,
                        order_data.order_id,
                    ),
                )
                > 0
            )
        except pyodbc.Error as exc:
            oid = order_data.order_id if order_data.order_id is not None else 0
            raise FoodExpressError(f"Failed to update order #{oid}: {exc}") from exc

    def update_order_status(self, order_id: int, new_status: str) -> bool:
        normalized = new_status.strip().upper()
        if not normalized:
            raise InvalidOrderStatusError("Order status cannot be empty.")
        sql = "UPDATE dbo.[Order] SET Status = ? WHERE OrderID = ?"
        try:
            updated = self._db.execute_non_query(sql, (normalized, order_id)) > 0
            if not updated:
                raise OrderNotFoundError(f"Order #{order_id} was not found.")
            return True
        except OrderNotFoundError:
            raise
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to update status for order #{order_id}: {exc}") from exc

    def calculate_order_total(self, order: Order | int | None = None, order_id: int | None = None) -> Decimal:
        if order_id is None and isinstance(order, int) and not isinstance(order, bool):
            order_id = order
            order = None

        if order is not None and getattr(order, "total_amount", None) is not None:
            return Decimal(str(order.total_amount))

        if order_id is not None:
            sql = "SELECT TotalAmount FROM dbo.[Order] WHERE OrderID = ?"
            try:
                with self._db.session() as (_, cursor):
                    row = cursor.execute(sql, (order_id,)).fetchone()
                    if not row:
                        raise OrderNotFoundError(f"Order #{order_id} was not found.")
                    raw_total = row[0] if not hasattr(row, "TotalAmount") else getattr(row, "TotalAmount", row[0])
                    return Decimal(str(raw_total)) if raw_total is not None else Decimal("0.00")
            except OrderNotFoundError:
                raise
            except pyodbc.Error as exc:
                raise FoodExpressError(f"Failed to calculate total for order #{order_id}: {exc}") from exc

        return Decimal("0.00")

    def charge_payment(
        self,
        order: Order | None = None,
        amount: Decimal | float | None = None,
        method: str = "CARD",
    ) -> bool:
        if order is not None and hasattr(order, "mark_paid"):
            order.mark_paid()
        elif order is not None and hasattr(order, "status"):
            order.status = "PAID"
        return True

    def check_delivery_timeouts(self, max_minutes: int = 45, timeout_minutes: int | None = None) -> list[Order]:
        limit_minutes = timeout_minutes if timeout_minutes is not None else max_minutes
        orders = self.get_all_orders()
        now = datetime.now()
        timed_out: list[Order] = []
        for item in orders:
            status_upper = (item.status or "").upper()
            if status_upper in {"DELIVERED", "CANCELLED", "COMPLETED"}:
                continue
            elapsed_minutes = (now - item.order_date).total_seconds() / 60.0
            if elapsed_minutes > limit_minutes:
                timed_out.append(item)
        if timed_out:
            raise DeliveryTimeoutError(f"{len(timed_out)} order(s) exceeded the {limit_minutes}-minute delivery timeout.")
        return timed_out

    def delete_order(self, order_id: int) -> bool:
        delete_items_sql = "DELETE FROM dbo.OrderItem WHERE OrderID = ?"
        delete_order_sql = "DELETE FROM dbo.[Order] WHERE OrderID = ?"
        try:
            with self._db.session(autocommit=False) as (_, cursor):
                try:
                    cursor.execute(delete_order_sql, (order_id,))
                    return int(cursor.rowcount) > 0
                except pyodbc.Error as exc:
                    if "547" not in str(exc) and "FK_OrderItem_Order" not in str(exc):
                        raise
                    cursor.execute(delete_items_sql, (order_id,))
                    cursor.execute(delete_order_sql, (order_id,))
                    return int(cursor.rowcount) > 0
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to delete order #{order_id}: {exc}") from exc