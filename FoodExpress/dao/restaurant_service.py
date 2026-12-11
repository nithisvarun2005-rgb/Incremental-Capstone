import pyodbc
from dao.database_context import DatabaseContext
from dao.interfaces import IRestaurantService
from entity.restaurant import Restaurant
from exception.exceptions import FoodExpressError
from util.db_connection import DBConnection


class RestaurantService(IRestaurantService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        self._db = db_context or DatabaseContext()
        try:
            RestaurantService.connection = DBConnection.get_connection()
        except RuntimeError:
            RestaurantService.connection = None

    def get_restaurant_by_id(self, restaurant_id: int) -> Restaurant | None:
        sql = """
        SELECT RestaurantID, Name, Cuisine, City, CapacityPerHour
        FROM dbo.Restaurant WHERE RestaurantID = ?
        """
        try:
            row = self._db.fetch_one(sql, (restaurant_id,))
            if not row:
                return None
            return Restaurant(
                restaurant_id=row.RestaurantID,
                name=row.Name,
                cuisine=row.Cuisine,
                city=row.City,
                capacity_per_hour=row.CapacityPerHour or 0,
                current_queue_size=0,
            )
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to retrieve restaurant #{restaurant_id}: {exc}") from exc

    def get_all_restaurants(self) -> list[Restaurant]:
        sql = """
        SELECT RestaurantID, Name, Cuisine, City, CapacityPerHour
        FROM dbo.Restaurant ORDER BY RestaurantID
        """
        try:
            rows = self._db.fetch_all(sql)
            return [
                Restaurant(
                    restaurant_id=r.RestaurantID,
                    name=r.Name,
                    cuisine=r.Cuisine,
                    city=r.City,
                    capacity_per_hour=r.CapacityPerHour or 0,
                    current_queue_size=0,
                )
                for r in rows
            ]
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to list restaurants: {exc}") from exc

    def add_restaurant(self, restaurant_data: Restaurant) -> Restaurant:
        sql = """
        INSERT INTO dbo.Restaurant (Name, Cuisine, City, CapacityPerHour)
        OUTPUT INSERTED.RestaurantID
        VALUES (?, ?, ?, ?)
        """
        try:
            with self._db.session() as (_, cursor):
                row = cursor.execute(
                    sql,
                    (
                        restaurant_data.name,
                        restaurant_data.cuisine,
                        restaurant_data.city,
                        restaurant_data.capacity_per_hour,
                    ),
                ).fetchone()
                restaurant_data.restaurant_id = int(row[0])
            return restaurant_data
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to add restaurant: {exc}") from exc

    def update_restaurant(self, restaurant_data: Restaurant) -> bool:
        sql = """
        UPDATE dbo.Restaurant
        SET Name = ?, Cuisine = ?, City = ?, CapacityPerHour = ?
        WHERE RestaurantID = ?
        """
        try:
            return (
                self._db.execute_non_query(
                    sql,
                    (
                        restaurant_data.name,
                        restaurant_data.cuisine,
                        restaurant_data.city,
                        restaurant_data.capacity_per_hour,
                        restaurant_data.restaurant_id,
                    ),
                )
                > 0
            )
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to update restaurant #{restaurant_data.restaurant_id}: {exc}") from exc

    def delete_restaurant(self, restaurant_id: int, cascade: bool = False) -> bool:
        delete_order_items_sql = """
        DELETE oi
        FROM dbo.OrderItem oi
        INNER JOIN dbo.[Order] o ON oi.OrderID = o.OrderID
        WHERE o.RestaurantID = ?
        """
        delete_orders_sql = "DELETE FROM dbo.[Order] WHERE RestaurantID = ?"
        delete_menu_items_sql = "DELETE FROM dbo.MenuItem WHERE RestaurantID = ?"
        delete_restaurant_sql = "DELETE FROM dbo.Restaurant WHERE RestaurantID = ?"

        try:
            with self._db.session(autocommit=False) as (_, cursor):
                if cascade:
                    cursor.execute(delete_order_items_sql, (restaurant_id,))
                    cursor.execute(delete_orders_sql, (restaurant_id,))
                    cursor.execute(delete_menu_items_sql, (restaurant_id,))
                    cursor.execute(delete_restaurant_sql, (restaurant_id,))
                    return int(cursor.rowcount) > 0
                try:
                    cursor.execute(delete_restaurant_sql, (restaurant_id,))
                    return int(cursor.rowcount) > 0
                except pyodbc.Error as exc:
                    if "547" not in str(exc) and "FK_Order_Restaurant" not in str(exc):
                        raise
                    cursor.execute(delete_order_items_sql, (restaurant_id,))
                    cursor.execute(delete_orders_sql, (restaurant_id,))
                    cursor.execute(delete_menu_items_sql, (restaurant_id,))
                    cursor.execute(delete_restaurant_sql, (restaurant_id,))
                    return int(cursor.rowcount) > 0
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to delete restaurant #{restaurant_id}: {exc}") from exc