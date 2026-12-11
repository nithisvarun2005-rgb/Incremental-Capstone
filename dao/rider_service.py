import pyodbc
from dao.database_context import DatabaseContext
from dao.interfaces import IRiderService
from entity.order import Order
from entity.rider import Rider
from exception.exceptions import FoodExpressError, RiderUnavailableError
from util.db_connection import DBConnection


class RiderService(IRiderService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        self._db = db_context or DatabaseContext()
        if db_context is None:
            try:
                RiderService.connection = DBConnection.get_connection()
            except (RuntimeError, FileNotFoundError):
                RiderService.connection = None

    @staticmethod
    def _row_to_rider(row: object) -> Rider:
        rider_id = int(getattr(row, "RiderID", 0))
        first_name = str(getattr(row, "Firstname", None) or getattr(row, "FirstName", None) or "")
        last_name = str(getattr(row, "Lastname", None) or getattr(row, "LastName", None) or "")
        vehicle_type = str(getattr(row, "VehicleType", None) or "Bike")
        status = str(getattr(row, "Status", None) or "AVAILABLE")
        phone = str(getattr(row, "Phone", None) or "0000000000")
        return Rider(
            rider_id=rider_id,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            vehicle_type=vehicle_type,
            status=status,
        )

    def get_rider_by_id(self, rider_id: int) -> Rider | None:
        sql = """
        SELECT RiderID, Firstname, Lastname, VehicleType, Status
        FROM dbo.Rider WHERE RiderID = ?
        """
        try:
            row = self._db.fetch_one(sql, (rider_id,))
            if not row:
                return None
            return self._row_to_rider(row)
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to retrieve rider #{rider_id}: {exc}") from exc

    def get_all_riders(self) -> list[Rider]:
        sql = """
        SELECT RiderID, Firstname, Lastname, VehicleType, Status
        FROM dbo.Rider ORDER BY RiderID
        """
        try:
            rows = self._db.fetch_all(sql)
            return [self._row_to_rider(r) for r in rows]
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to list riders: {exc}") from exc

    def add_rider(self, rider_data: Rider) -> Rider:
        sql = """
        INSERT INTO dbo.Rider (Firstname, Lastname, VehicleType, Status)
        OUTPUT INSERTED.RiderID
        VALUES (?, ?, ?, ?)
        """
        try:
            with self._db.session() as (_, cursor):
                row = cursor.execute(
                    sql,
                    (
                        rider_data.first_name,
                        rider_data.last_name,
                        rider_data.vehicle_type,
                        rider_data.status,
                    ),
                ).fetchone()
                rider_data.rider_id = int(row[0])
            return rider_data
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to add rider: {exc}") from exc

    def update_rider(self, rider_data: Rider) -> bool:
        sql = """
        UPDATE dbo.Rider
        SET Firstname = ?, Lastname = ?, VehicleType = ?, Status = ?
        WHERE RiderID = ?
        """
        try:
            return (
                self._db.execute_non_query(
                    sql,
                    (
                        rider_data.first_name,
                        rider_data.last_name,
                        rider_data.vehicle_type,
                        rider_data.status,
                        rider_data.rider_id,
                    ),
                )
                > 0
            )
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to update rider #{rider_data.rider_id}: {exc}") from exc

    def delete_rider(self, rider_id: int) -> bool:
        unassign_orders_sql = "UPDATE dbo.[Order] SET RiderID = NULL WHERE RiderID = ?"
        delete_rider_sql = "DELETE FROM dbo.Rider WHERE RiderID = ?"
        try:
            with self._db.session(autocommit=False) as (_, cursor):
                try:
                    cursor.execute(delete_rider_sql, (rider_id,))
                    return int(cursor.rowcount) > 0
                except pyodbc.Error as exc:
                    if "547" not in str(exc) and "FK_Order_Rider" not in str(exc):
                        raise
                    cursor.execute(unassign_orders_sql, (rider_id,))
                    cursor.execute(delete_rider_sql, (rider_id,))
                    return int(cursor.rowcount) > 0
        except pyodbc.Error as exc:
            raise FoodExpressError(f"Failed to delete rider #{rider_id}: {exc}") from exc

    def assign_rider(self, order: Order, rider: Rider) -> Rider:
        if rider.status.upper() != "AVAILABLE":
            raise RiderUnavailableError(f"Rider #{rider.rider_id} is not AVAILABLE (status={rider.status}).")
        order.assign_rider(rider)
        if rider.rider_id is not None and order.order_id is not None:
            try:
                with self._db.session() as (_, cursor):
                    cursor.execute("UPDATE dbo.Rider SET Status = ? WHERE RiderID = ?", (rider.status, rider.rider_id))
                    cursor.execute(
                        "UPDATE dbo.[Order] SET RiderID = ?, Status = ? WHERE OrderID = ?",
                        (rider.rider_id, order.status, order.order_id),
                    )
            except pyodbc.Error as exc:
                raise FoodExpressError(f"Failed to persist rider assignment: {exc}") from exc
        return rider