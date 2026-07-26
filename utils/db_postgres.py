import os
import psycopg2
import psycopg2.pool

class PostgresDB:
    def __init__(self):
        host = os.getenv("DB_HOST", "localhost")
        port = int(os.getenv("DB_PORT", "5432"))
        dbname = os.getenv("DB_NAME", "devops_ai_coach")
        user = os.getenv("DB_USER", "devops_user")
        password = os.getenv("DB_PASSWORD", "change_me_secure_password")

        self.dsn = f"host={host} port={port} dbname={dbname} user={user} password={password}"

        try:
            self.pool = psycopg2.pool.SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                dsn=self.dsn,
            )
            if not self.pool:
                raise RuntimeError("Connection pool creation failed")
        except Exception as e:
            print(f"❌ Failed to initialize connection pool: {e}")
            self.pool = None

    def get_conn(self):
        if not self.pool:
            raise RuntimeError("Connection pool not available")
        return self.pool.getconn()

    def put_conn(self, conn):
        if self.pool and conn:
            self.pool.putconn(conn)

    def execute_query(self, query, params=None):
        if not self.pool:
            raise RuntimeError("Connection pool not available")

        conn = None
        try:
            conn = self.get_conn()
            with conn.cursor() as cur:
                cur.execute(query, params or ())
                if cur.description:
                    cols = [d[0] for d in cur.description]
                    rows = cur.fetchall()
                    return [dict(zip(cols, r)) for r in rows]
                else:
                    conn.commit()
                    return []
        finally:
            if conn:
                self.put_conn(conn)

    def execute_non_query(self, query, params=None):
        if not self.pool:
            raise RuntimeError("Connection pool not available")

        conn = None
        try:
            conn = self.get_conn()
            with conn.cursor() as cur:
                cur.execute(query, params or ())
                conn.commit()
        finally:
            if conn:
                self.put_conn(conn)

    def table_exists(self, table_name):
        sql = """
        SELECT EXISTS (
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema = 'public'
              AND table_name = %s
        );
        """
        rows = self.execute_query(sql, (table_name,))
        return bool(rows and rows[0]["exists"])

    def create_table_if_not_exists(self, create_sql):
        # Expects full CREATE TABLE IF NOT EXISTS ... statement
        self.execute_non_query(create_sql)

# Global instance
db = PostgresDB()
