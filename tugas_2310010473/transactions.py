#!/usr/bin/env python3
# transactions.py - CRUD untuk tabel transactions (tampilan ambil dari view v_transaksi_lengkap)
import sys
import os
import datetime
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


# ---------------- TRANSACTIONS WINDOW ----------------
STATUSES = ("dalam proses", "selesai", "diambil")


class TransactionsWindow(QMainWindow):
    menu_requested = Signal()  # sinyal ke Main Menu

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Transaksi - Transactions")
        self.resize(1000, 640)

        # Load UI
        self.ui = load_ui("transactions.ui")

        # Ambil komponen dari UI
        self.table = self.ui.findChild(QTableWidget, "tableTransactions")
        self.btnRefresh = self.ui.findChild(QPushButton, "btnRefresh")
        self.btnAdd = self.ui.findChild(QPushButton, "btnAdd")
        self.btnEdit = self.ui.findChild(QPushButton, "btnEdit")
        self.btnDelete = self.ui.findChild(QPushButton, "btnDelete")

        # === Tombol Kembali ke Menu Utama ===
        self.btnBack = QPushButton("Kembali", self.ui)
        self.btnBack.setGeometry(820, 580, 160, 40)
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
            ["No", "Pelanggan", "Petugas", "No. Nota", "Status", "Total", "Tanggal", "ID_DB"]
        )

        # Hubungkan tombol CRUD
        self.btnRefresh.clicked.connect(self.load_data)
        self.btnAdd.clicked.connect(self.add_item)
        self.btnEdit.clicked.connect(self.edit_item)
        self.btnDelete.clicked.connect(self.del_item)

        self.setCentralWidget(self.ui)
        self.load_data()

    def back_to_menu(self):
        """Kirim sinyal ke Main Menu"""
        self.menu_requested.emit()
        self.close()

    # ---------------- Helper ----------------
    def _selected_id(self):
        """Mengambil ID asli dari kolom tersembunyi"""
        row = self.table.currentRow()
        if row < 0:
            return None
        id_item = self.table.item(row, 7)
        if not id_item:
            return None
        try:
            return int(id_item.text())
        except ValueError:
            return None

    # ---------------- CRUD ----------------
    def load_data(self):
        """Menampilkan data transaksi dari view v_transaksi_lengkap"""
        try:
            rows = db.query("""
                SELECT transaksi_id, pelanggan, petugas, receipt, status, total_amount, date
                FROM v_transaksi_lengkap
                ORDER BY transaksi_id ASC
            """)
            self.table.setRowCount(len(rows))
            for r, row in enumerate(rows):
                self.table.setItem(r, 0, QTableWidgetItem(str(r + 1)))
                self.table.setItem(r, 1, QTableWidgetItem(row.get("pelanggan") or ""))
                self.table.setItem(r, 2, QTableWidgetItem(row.get("petugas") or ""))
                self.table.setItem(r, 3, QTableWidgetItem(row.get("receipt") or ""))
                self.table.setItem(r, 4, QTableWidgetItem(row.get("status") or ""))
                self.table.setItem(r, 5, QTableWidgetItem(str(row.get("total_amount"))))
                self.table.setItem(r, 6, QTableWidgetItem(str(row.get("date"))))
                self.table.setItem(r, 7, QTableWidgetItem(str(row["transaksi_id"])))
            self.table.setColumnHidden(7, True)
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal memuat data:\n{e}")

    def add_item(self):
        """Menambah transaksi baru"""
        receipt, ok = QInputDialog.getText(self, "Tambah Transaksi", "No. Nota (unik):")
        if not ok or not receipt.strip():
            return
        cust_id_text, ok = QInputDialog.getText(self, "Tambah Transaksi", "ID Pelanggan (boleh kosong):")
        if not ok:
            return
        user_id_text, ok = QInputDialog.getText(self, "Tambah Transaksi", "ID Petugas (boleh kosong):")
        if not ok:
            return
        total_text, ok = QInputDialog.getText(self, "Tambah Transaksi", "Total (misal 0.00):", text="0.00")
        if not ok:
            return
        status, ok = QInputDialog.getItem(self, "Tambah Transaksi", "Status:", STATUSES, 0, False)
        if not ok:
            return
        date_text, ok = QInputDialog.getText(
            self, "Tambah Transaksi", "Tanggal (YYYY-MM-DD):", text=str(datetime.date.today())
        )
        if not ok:
            return
        try:
            cust_id = int(cust_id_text) if cust_id_text.strip() else None
            user_id = int(user_id_text) if user_id_text.strip() else None
        except ValueError:
            QMessageBox.warning(self, "Input", "ID Pelanggan/Petugas harus angka.")
            return
        try:
            db.execute("""
                INSERT INTO transactions(customer_id, user_id, receipt, date, total_amount, status)
                VALUES(%s, %s, %s, %s, %s, %s)
            """, (cust_id, user_id, receipt.strip(), date_text.strip(), float(total_text), status))
            self.load_data()
            QMessageBox.information(self, "Sukses", "Transaksi berhasil ditambahkan.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menambah transaksi:\n{e}")

    def edit_item(self):
        """Mengedit transaksi"""
        tid = self._selected_id()
        if not tid:
            QMessageBox.information(self, "Ubah Transaksi", "Pilih baris terlebih dahulu.")
            return
        row = db.query(
            "SELECT customer_id, user_id, receipt, date, total_amount, status FROM transactions WHERE id=%s",
            (tid,)
        )
        if not row:
            QMessageBox.warning(self, "Ubah Transaksi", "Data tidak ditemukan.")
            return
        cur = row[0]

        receipt, ok = QInputDialog.getText(self, "Ubah Transaksi", "No. Nota:", text=cur.get("receipt") or "")
        if not ok or not receipt.strip():
            return
        cust_id_text, ok = QInputDialog.getText(
            self, "Ubah Transaksi", "ID Pelanggan:", text=str(cur.get("customer_id") or "")
        )
        if not ok:
            return
        user_id_text, ok = QInputDialog.getText(
            self, "Ubah Transaksi", "ID Petugas:", text=str(cur.get("user_id") or "")
        )
        if not ok:
            return
        total_text, ok = QInputDialog.getText(
            self, "Ubah Transaksi", "Total:", text=str(cur.get("total_amount") or "0.00")
        )
        if not ok:
            return
        status, ok = QInputDialog.getItem(
            self, "Ubah Transaksi", "Status:",
            STATUSES, STATUSES.index(cur.get("status", "dalam proses")), False
        )
        if not ok:
            return
        date_text, ok = QInputDialog.getText(
            self, "Ubah Transaksi", "Tanggal (YYYY-MM-DD):", text=str(cur.get("date") or "")
        )
        if not ok:
            return
        try:
            cust_id = int(cust_id_text) if cust_id_text.strip() else None
            user_id = int(user_id_text) if user_id_text.strip() else None
        except ValueError:
            QMessageBox.warning(self, "Input", "ID Pelanggan/Petugas harus angka.")
            return
        try:
            db.execute("""
                UPDATE transactions
                SET customer_id=%s, user_id=%s, receipt=%s, date=%s, total_amount=%s, status=%s
                WHERE id=%s
            """, (cust_id, user_id, receipt.strip(), date_text.strip(), float(total_text), status, tid))
            self.load_data()
            QMessageBox.information(self, "Sukses", "Data transaksi berhasil diubah.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal mengubah transaksi:\n{e}")

    def del_item(self):
        """Menghapus transaksi"""
        tid = self._selected_id()
        if not tid:
            QMessageBox.information(self, "Hapus Transaksi", "Pilih baris terlebih dahulu.")
            return
        if QMessageBox.question(
            self,
            "Konfirmasi",
            "Hapus transaksi terpilih? (detail terkait akan ikut terhapus)",
            QMessageBox.Yes | QMessageBox.No
        ) == QMessageBox.Yes:
            try:
                db.execute("DELETE FROM transactions WHERE id=%s", (tid,))
                self.load_data()
                QMessageBox.information(self, "Sukses", "Transaksi berhasil dihapus.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal menghapus transaksi:\n{e}")


# ---------------- MAIN ----------------
def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLESHEET)
    w = TransactionsWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
