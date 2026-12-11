from decimal import Decimal
import pyodbc
from dao.database_context import DatabaseContext
from dao.interfaces import IMenuItemService
from entity.menu_item import MenuItem
from exception.exceptions import FoodExpressError, InvalidMenuItemError
from util.db_connection import DBConnection


class MenuItemService(IMenuItemService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        self._db = db_context or DatabaseContext()
        try:
            MenuItemService.connection = DBConnection.get_connection()
        except RuntimeError:
            MenuItemService.connection = None

    def get_menu_item_by_id(self, menu_item_id: int) -> MenuItem | None:
        sql = "SELECT ItemID, RestaurantID, ItemName, Price FROM dbo.MenuItem WHERE ItemID = ?"
        try:
            row = self._db.fetch_one(sql, (menu_item_id,))
            if not row:
                return None
            return MenuItem(
                item_id=row.ItemID,
                restaurant_id=row.RestaurantID,
                item_name=row.ItemName,
                price=Decimal(str(row.Price)),
            )
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to retrieve menu item #{menu_item_id}: {exc}") from exc

    def get_all_menu_items(self) -> list[MenuItem]:
        sql = "SELECT ItemID, RestaurantID, ItemName, Price FROM dbo.MenuItem ORDER BY ItemID"
        try:
            rows = self._db.fetch_all(sql)
            return [
                MenuItem(
                    item_id=r.ItemID,
                    restaurant_id=r.RestaurantID,
                    item_name=r.ItemName,
                    price=Decimal(str(r.Price)),
                )
                for r in rows
            ]
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to list menu items: {exc}") from exc

    def add_menu_item(self, menu_item_data: MenuItem) -> MenuItem:
        if Decimal(str(menu_item_data.price)) < Decimal("0.00"):
            raise InvalidMenuItemError("Menu item price cannot be negative.")
        sql = """
        INSERT INTO dbo.MenuItem (RestaurantID, ItemName, Price)
        OUTPUT INSERTED.ItemID
        VALUES (?, ?, ?)
        """
        try:
            with self._db.session() as (_, cursor):
                row = cursor.execute(
                    sql,
                    (menu_item_data.restaurant_id, menu_item_data.item_name, Decimal(str(menu_item_data.price))),
                ).fetchone()
                menu_item_data.item_id = int(row[0])
            return menu_item_data
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to add menu item: {exc}") from exc

    def update_menu_item(self, menu_item_data: MenuItem) -> bool:
        if Decimal(str(menu_item_data.price)) < Decimal("0.00"):
            raise InvalidMenuItemError("Menu item price cannot be negative.")
        sql = """
        UPDATE dbo.MenuItem
        SET RestaurantID = ?, ItemName = ?, Price = ?
        WHERE ItemID = ?
        """
        try:
            return (
                self._db.execute_non_query(
                    sql,
                    (
                        menu_item_data.restaurant_id,
                        menu_item_data.item_name,
                        Decimal(str(menu_item_data.price)),
                        menu_item_data.item_id,
                    ),
                )
                > 0
            )
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to update menu item #{menu_item_data.item_id}: {exc}") from exc

    def delete_menu_item(self, menu_item_id: int) -> bool:
        delete_order_items_sql = "DELETE FROM dbo.OrderItem WHERE ItemId = ?"
        delete_menu_item_sql = "DELETE FROM dbo.MenuItem WHERE ItemID = ?"
        try:
            with self._db.session(autocommit=False) as (_, cursor):
                try:
                    cursor.execute(delete_menu_item_sql, (menu_item_id,))
                    return int(cursor.rowcount) > 0
                except pyodbc.Error as exc:
                    if "547" not in str(exc) and "FK_OrderItem_Item" not in str(exc):
                        raise
                    cursor.execute(delete_order_items_sql, (menu_item_id,))
                    cursor.execute(delete_menu_item_sql, (menu_item_id,))
                    return int(cursor.rowcount) > 0
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to delete menu item #{menu_item_id}: {exc}") from exc