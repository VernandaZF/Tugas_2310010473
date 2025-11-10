#!/usr/bin/env python3
# main.py - Menjalankan Laundry Management dari Main Menu (PySide6)
import sys
import os
from PySide6 import QtWidgets, QtUiTools
from PySide6.QtCore import QFile
import mysql.connector
from main_menu import MainMenuWindow  # pastikan file main_menu.py ada di direktori sama


# ---------------- STYLESHEET ----------------
DARK_STYLESHEET = """
QWidget { background-color: #111317; color: #E6E8EC; font-size: 14px; }
QFrame#card { background-color: #1A1D23; border-radius: 14px; border: 1px solid #2A2F37; }
QPushButton { background-color: #2A2F37; padding: 8px 14px; border-radius: 10px; border: 1px solid #3A404A; }
QPushButton:hover { background-color: #343A46; }
QPushButton:pressed { background-color: #2C323C; }
QTableWidget { gridline-color: #2E3440; selection-background-color: #2D89EF; selection-color: #FFFFFF; alternate-background-color: #161A20; }
QHeaderView::section { background-color: #151920; color: #E6E8EC; padding: 6px; border: 0px; border-bottom: 1px solid #2A2F37; }
"""


# ---------------- UI LOADER ----------------
def load_ui(filename):
    """Membuka file .ui dengan QtUiTools"""
    if not os.path.exists(filename):
        raise FileNotFoundError(f"UI file tidak ditemukan: {filename}")
    loader = QtUiTools.QUiLoader()
    ui_file = QFile(filename)
    ui_file.open(QFile.ReadOnly)
    widget = loader.load(ui_file)
    ui_file.close()
    return widget


# ---------------- DATABASE WRAPPER ----------------
class Database:
    """Kelas pembungkus koneksi MySQL menggunakan mysql.connector"""
    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = int(os.getenv("DB_PORT", 3306))
        self.user = os.getenv("DB_USER", "root")
        self.password = os.getenv("DB_PASSWORD", "")
        self.database = os.getenv("DB_NAME", "db_2310010473")
        self.conn = None

    def connect(self):
        """Membuat koneksi ke database"""
        if not self.conn or not self.conn.is_connected():
            self.conn = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database
            )

    def query(self, sql, params=None):
        """Menjalankan query SELECT dan mengembalikan hasil sebagai list of dict"""
        self.connect()
        cur = self.conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        rows = cur.fetchall()
        cur.close()
        return rows

    def execute(self, sql, params=None):
        """Menjalankan INSERT/UPDATE/DELETE"""
        self.connect()
        cur = self.conn.cursor()
        cur.execute(sql, params or ())
        self.conn.commit()
        cur.close()


# ---------------- MAIN FUNCTION ----------------
def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLESHEET)

    # Jalankan Main Menu
    window = MainMenuWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
