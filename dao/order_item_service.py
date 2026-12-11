import pyodbc
from dao.database_context import DatabaseContext
from dao.interfaces import IOrderItemService
from entity.menu_item import MenuItem
from entity.order_item import OrderItem
from exception.exceptions import FoodExpressError, InvalidMenuItemError
from util.db_connection import DBConnection


class OrderItemService(IOrderItemService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        self._db = db_context or DatabaseContext()
        try:
            OrderItemService.connection = DBConnection.get_connection()
        except RuntimeError:
            OrderItemService.connection = None

    def get_order_item_by_id(self, order_item_id: int) -> OrderItem | None:
        sql = "SELECT OrderItemID, OrderID, ItemID, Quantity FROM dbo.OrderItem WHERE OrderItemID = ?"
        try:
            row = self._db.fetch_one(sql, (order_item_id,))
            if not row:
                return None
            return OrderItem(
                order_item_id=row.OrderItemID,
                order_id=row.OrderID,
                menu_item=MenuItem(item_id=row.ItemID),
                quantity=row.Quantity,
            )
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to retrieve order item #{order_item_id}: {exc}") from exc

    def get_all_order_items(self) -> list[OrderItem]:
        sql = "SELECT OrderItemID, OrderID, ItemID, Quantity FROM dbo.OrderItem ORDER BY OrderItemID"
        try:
            rows = self._db.fetch_all(sql)
            return [
                OrderItem(
                    order_item_id=r.OrderItemID,
                    order_id=r.OrderID,
                    menu_item=MenuItem(item_id=r.ItemID),
                    quantity=r.Quantity,
                )
                for r in rows
            ]
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to list order items: {exc}") from exc

    def add_order_item(self, order_item_data: OrderItem) -> OrderItem:
        if order_item_data.quantity <= 0:
            raise InvalidMenuItemError("Quantity must be greater than zero.")
        sql = """
        INSERT INTO dbo.OrderItem (OrderID, ItemID, Quantity)
        OUTPUT INSERTED.OrderItemID
        VALUES (?, ?, ?)
        """
        item_id = order_item_data.menu_item.item_id if order_item_data.menu_item else None
        try:
            with self._db.session() as (_, cursor):
                row = cursor.execute(sql, (order_item_data.order_id, item_id, order_item_data.quantity)).fetchone()
                order_item_data.order_item_id = int(row[0])
            return order_item_data
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to add order item: {exc}") from exc

    def update_order_item(self, order_item_data: OrderItem) -> bool:
        if order_item_data.quantity <= 0:
            raise InvalidMenuItemError("Quantity must be greater than zero.")
        sql = """
        UPDATE dbo.OrderItem
        SET OrderID = ?, ItemID = ?, Quantity = ?
        WHERE OrderItemID = ?
        """
        item_id = order_item_data.menu_item.item_id if order_item_data.menu_item else None
        try:
            return (
                self._db.execute_non_query(
                    sql,
                    (order_item_data.order_id, item_id, order_item_data.quantity, order_item_data.order_item_id),
                )
                > 0
            )
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to update order item #{order_item_data.order_item_id}: {exc}") from exc

    def delete_order_item(self, order_item_id: int) -> bool:
        sql = "DELETE FROM dbo.OrderItem WHERE OrderItemID = ?"
        try:
            return self._db.execute_non_query(sql, (order_item_id,)) > 0
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to delete order item #{order_item_id}: {exc}") from exc