import pyodbc
from util.property_util import PropertyUtil


class DBConnection:
    connection: pyodbc.Connection | None = None

    @staticmethod
    def get_connection(conn_str: str | None = None) -> pyodbc.Connection:
        try:
            effective_str = conn_str or PropertyUtil.get_property_string()
            conn = pyodbc.connect(effective_str, autocommit=False)
            conn.timeout = 10
            DBConnection.connection = conn
            return conn
        except pyodbc.Error as exc:
            raise RuntimeError(f"Database connection failed: {exc}") from exc