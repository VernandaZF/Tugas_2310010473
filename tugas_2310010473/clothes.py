#!/usr/bin/env python3
# clothes.py - CRUD untuk tabel clothes
import sys
import os
from PySide6 import QtWidgets, QtUiTools
from PySide6.QtCore import QFile, Signal
from PySide6.QtWidgets import (
    QMainWindow, QTableWidget, QPushButton, QTableWidgetItem,
    QMessageBox, QInputDialog
)
import mysql.connector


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


# ---------------- TABEL HEADER ----------------
def set_table_headers(table, headers):
    """Menyetel header tabel dan tampilan dasar"""
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setAlternatingRowColors(True)
    table.horizontalHeader().setStretchLastSection(True)
    table.horizontalHeader().setDefaultSectionSize(150)
    table.verticalHeader().setVisible(False)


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


db = Database()


# ---------------- CLOTHES WINDOW ----------------
class ClothesWindow(QMainWindow):
    menu_requested = Signal()  # sinyal ke Main Menu

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pakaian - Clothes")
        self.resize(900, 600)

        # Load UI
        self.ui = load_ui("clothes.ui")

        # Ambil elemen UI
        self.table = self.ui.findChild(QTableWidget, "tableClothes")
        self.btnRefresh = self.ui.findChild(QPushButton, "btnRefresh")
        self.btnAdd = self.ui.findChild(QPushButton, "btnAdd")
        self.btnEdit = self.ui.findChild(QPushButton, "btnEdit")
        self.btnDelete = self.ui.findChild(QPushButton, "btnDelete")

        # === Tombol Kembali ke Menu Utama ===
        self.btnBack = QPushButton("Kembali", self.ui)
        self.btnBack.setGeometry(720, 540, 160, 40)
        self.btnBack.setStyleSheet("""
            QPushButton {
                background-color: #2A2F37;
                border-radius: 10px;
                color: #E6E8EC;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #343A46; }
            QPushButton:pressed { background-color: #2C323C; }
        """)
        self.btnBack.clicked.connect(self.back_to_menu)

        # Set header tabel
        set_table_headers(
            self.table,
            ["No", "Nama", "Tipe", "Dibuat", "Diubah", "ID_DB"]
        )

        # Hubungkan tombol ke fungsi CRUD
        self.btnRefresh.clicked.connect(self.load_data)
        self.btnAdd.clicked.connect(self.add_item)
        self.btnEdit.clicked.connect(self.edit_item)
        self.btnDelete.clicked.connect(self.del_item)

        self.setCentralWidget(self.ui)
        self.load_data()

    def back_to_menu(self):
        """Emit sinyal untuk kembali ke menu utama"""
        self.menu_requested.emit()
        self.close()

    # ---------------- Helper ----------------
    def _selected_id(self):
        """Mengambil ID asli dari kolom tersembunyi"""
        row = self.table.currentRow()
        if row < 0:
            return None
        id_item = self.table.item(row, 5)
        if not id_item:
            return None
        try:
            return int(id_item.text())
        except ValueError:
            return None

    # ---------------- CRUD ----------------
    def load_data(self):
        """Menampilkan data pakaian ke tabel"""
        try:
            rows = db.query("SELECT id, name, type, created_at, updated_at FROM clothes ORDER BY id ASC")
            self.table.setRowCount(len(rows))
            for r, row in enumerate(rows):
                self.table.setItem(r, 0, QTableWidgetItem(str(r + 1)))
                self.table.setItem(r, 1, QTableWidgetItem(row["name"]))
                self.table.setItem(r, 2, QTableWidgetItem(row.get("type") or ""))
                self.table.setItem(r, 3, QTableWidgetItem(str(row["created_at"])))
                self.table.setItem(r, 4, QTableWidgetItem(str(row["updated_at"])))
                self.table.setItem(r, 5, QTableWidgetItem(str(row["id"])))
            self.table.setColumnHidden(5, True)
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal memuat data:\n{e}")

    def add_item(self):
        """Menambah pakaian baru"""
        name, ok = QInputDialog.getText(self, "Tambah Pakaian", "Nama:")
        if not ok or not name.strip():
            return
        typ, ok = QInputDialog.getText(self, "Tambah Pakaian", "Tipe (opsional):")
        if not ok:
            return
        try:
            db.execute(
                "INSERT INTO clothes(name, type) VALUES(%s, %s)",
                (name.strip(), typ or None),
            )
            self.load_data()
            QMessageBox.information(self, "Sukses", "Pakaian berhasil ditambahkan.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menambah pakaian:\n{e}")

    def edit_item(self):
        """Mengubah data pakaian"""
        cid = self._selected_id()
        if not cid:
            QMessageBox.information(self, "Ubah Pakaian", "Pilih baris terlebih dahulu.")
            return
        row = db.query("SELECT name, type FROM clothes WHERE id=%s", (cid,))
        if not row:
            QMessageBox.warning(self, "Ubah Pakaian", "Data tidak ditemukan.")
            return
        cur = row[0]

        name, ok = QInputDialog.getText(self, "Ubah Pakaian", "Nama:", text=cur["name"] or "")
        if not ok or not name.strip():
            return
        typ, ok = QInputDialog.getText(self, "Ubah Pakaian", "Tipe:", text=cur.get("type") or "")
        if not ok:
            return
        try:
            db.execute(
                "UPDATE clothes SET name=%s, type=%s WHERE id=%s",
                (name.strip(), typ or None, cid),
            )
            self.load_data()
            QMessageBox.information(self, "Sukses", "Data pakaian berhasil diubah.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal mengubah pakaian:\n{e}")

    def del_item(self):
        """Menghapus data pakaian"""
        cid = self._selected_id()
        if not cid:
            QMessageBox.information(self, "Hapus Pakaian", "Pilih baris terlebih dahulu.")
            return
        if (
            QMessageBox.question(
                self,
                "Konfirmasi",
                "Hapus pakaian terpilih?",
                QMessageBox.Yes | QMessageBox.No,
            )
            == QMessageBox.Yes
        ):
            try:
                db.execute("DELETE FROM clothes WHERE id=%s", (cid,))
                self.load_data()
                QMessageBox.information(self, "Sukses", "Pakaian berhasil dihapus.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal menghapus pakaian:\n{e}")


# ---------------- MAIN ----------------
def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLESHEET)
    w = ClothesWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
