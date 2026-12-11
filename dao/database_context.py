from contextlib import contextmanager
from typing import Any, Iterator
import pyodbc
from util.db_connection import DBConnection


class DatabaseContext:
    def __init__(self, conn_str: str | None = None) -> None:
        self._conn_str = conn_str

    def open_connection(self) -> pyodbc.Connection:
        return DBConnection.get_connection(self._conn_str)

    @contextmanager
    def session(self, autocommit: bool = False) -> Iterator[tuple[pyodbc.Connection, pyodbc.Cursor]]:
        conn = self.open_connection()
        conn.autocommit = autocommit
        cursor = conn.cursor()
        try:
            yield conn, cursor
            if not autocommit:
                conn.commit()
        except Exception:
            if not autocommit:
                try:
                    conn.rollback()
                except pyodbc.Error:
                    pass
            raise
        finally:
            try:
                cursor.close()
            finally:
                conn.close()

    def fetch_one(self, sql: str, params: tuple[Any, ...] = ()) -> Any:
        with self.session(autocommit=True) as (_, cursor):
            return cursor.execute(sql, params).fetchone()

    def fetch_all(self, sql: str, params: tuple[Any, ...] = ()) -> list[Any]:
        with self.session(autocommit=True) as (_, cursor):
            return cursor.execute(sql, params).fetchall()

    def execute_non_query(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        with self.session(autocommit=False) as (_, cursor):
            cursor.execute(sql, params)
            return int(cursor.rowcount)