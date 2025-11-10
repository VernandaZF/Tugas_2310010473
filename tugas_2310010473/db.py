# db.py - koneksi database MariaDB/MySQL
import os, pymysql

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "db_2310010473"),
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True,
}

class DB:
    def __init__(self, conf=None):
        self.conf = conf or DB_CONFIG
        self.conn = None

    def connect(self):
        if self.conn is None or not self.conn.open:
            self.conn = pymysql.connect(**self.conf)
        return self.conn

    def query(self, sql, params=None):
        with self.connect().cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()

    def execute(self, sql, params=None):
        with self.connect().cursor() as cur:
            cur.execute(sql, params or ())
        return True

db = DB()
