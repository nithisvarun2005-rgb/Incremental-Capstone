import pyodbc
from dao.database_context import DatabaseContext
from dao.interfaces import ICustomerService
from entity.customer import Customer
from exception.exceptions import FoodExpressError
from util.db_connection import DBConnection


class CustomerService(ICustomerService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        self._db = db_context or DatabaseContext()
        try:
            CustomerService.connection = DBConnection.get_connection()
        except RuntimeError:
            CustomerService.connection = None

    def get_customer_by_id(self, customer_id: int) -> Customer | None:
        sql = "SELECT CustomerID, FirstName, LastName, Phone, Address FROM dbo.Customer WHERE CustomerID = ?"
        try:
            row = self._db.fetch_one(sql, (customer_id,))
            if not row:
                return None
            return Customer(
                customer_id=row.CustomerID,
                first_name=row.FirstName,
                last_name=row.LastName,
                phone=row.Phone,
                address=row.Address,
            )
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to retrieve customer #{customer_id}: {exc}") from exc

    def get_all_customers(self) -> list[Customer]:
        sql = "SELECT CustomerID, FirstName, LastName, Phone, Address FROM dbo.Customer ORDER BY CustomerID"
        try:
            rows = self._db.fetch_all(sql)
            return [
                Customer(
                    customer_id=r.CustomerID,
                    first_name=r.FirstName,
                    last_name=r.LastName,
                    phone=r.Phone,
                    address=r.Address,
                )
                for r in rows
            ]
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to list customers: {exc}") from exc

    def add_customer(self, customer_data: Customer) -> Customer:
        if not customer_data.phone.strip():
            raise ValueError("Customer phone must be non-blank.")
        sql = """
        INSERT INTO dbo.Customer (FirstName, LastName, Phone, Address)
        OUTPUT INSERTED.CustomerID
        VALUES (?, ?, ?, ?)
        """
        try:
            with self._db.session() as (_, cursor):
                row = cursor.execute(
                    sql,
                    (customer_data.first_name, customer_data.last_name, customer_data.phone, customer_data.address),
                ).fetchone()
                customer_data.customer_id = int(row[0])
            return customer_data
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to add customer: {exc}") from exc

    def update_customer(self, customer_data: Customer) -> bool:
        if not customer_data.phone.strip():
            raise ValueError("Customer phone must be non-blank.")
        sql = """
        UPDATE dbo.Customer
        SET FirstName = ?, LastName = ?, Phone = ?, Address = ?
        WHERE CustomerID = ?
        """
        try:
            return (
                self._db.execute_non_query(
                    sql,
                    (
                        customer_data.first_name,
                        customer_data.last_name,
                        customer_data.phone,
                        customer_data.address,
                        customer_data.customer_id,
                    ),
                )
                > 0
            )
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to update customer #{customer_data.customer_id}: {exc}") from exc

    def delete_customer(self, customer_id: int) -> bool:
        delete_order_items_sql = """
        DELETE oi
        FROM dbo.OrderItem oi
        INNER JOIN dbo.[Order] o ON oi.OrderID = o.OrderID
        WHERE o.CustomerID = ?
        """
        delete_orders_sql = "DELETE FROM dbo.[Order] WHERE CustomerID = ?"
        delete_customer_sql = "DELETE FROM dbo.Customer WHERE CustomerID = ?"

        try:
            with self._db.session(autocommit=False) as (_, cursor):
                try:
                    cursor.execute(delete_customer_sql, (customer_id,))
                    return int(cursor.rowcount) > 0
                except pyodbc.Error as exc:
                    if "547" not in str(exc) and "FK_Order_Customer" not in str(exc):
                        raise
                    cursor.execute(delete_order_items_sql, (customer_id,))
                    cursor.execute(delete_orders_sql, (customer_id,))
                    cursor.execute(delete_customer_sql, (customer_id,))
                    return int(cursor.rowcount) > 0
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to delete customer #{customer_id}: {exc}") from exc