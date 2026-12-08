"""PostgreSQL connection pool that replaces connections the server has dropped"""

import psycopg2
from psycopg2.pool import ThreadedConnectionPool


class CheckedConnectionPool(ThreadedConnectionPool):
    def getconn(self, key=None):
        for _ in range(self.maxconn):
            conn = super().getconn(key)
            try:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                conn.rollback()
                return conn
            except (psycopg2.OperationalError, psycopg2.InterfaceError):
                self.putconn(conn, close=True)
        return super().getconn(key)
