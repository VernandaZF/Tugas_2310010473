#!/usr/bin/env python3
# transaction_detail.py - CRUD untuk tabel transaction_detail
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


# ---------------- TRANSACTION DETAIL WINDOW ----------------
class TransactionDetailWindow(QMainWindow):
    menu_requested = Signal()  # sinyal kembali ke menu utama

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Detail Transaksi - Transaction Detail")
        self.resize(1000, 640)

        # Load UI
        self.ui = load_ui("transaction_detail.ui")

        # Ambil komponen dari UI
        self.table = self.ui.findChild(QTableWidget, "tableTransactionDetail")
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
            ["No", "ID Transaksi", "ID Pakaian", "Qty", "Harga", "Subtotal", "ID_DB"]
        )

        # Hubungkan tombol CRUD
        self.btnRefresh.clicked.connect(self.load_data)
        self.btnAdd.clicked.connect(self.add_item)
        self.btnEdit.clicked.connect(self.edit_item)
        self.btnDelete.clicked.connect(self.del_item)

        self.setCentralWidget(self.ui)
        self.load_data()

    def back_to_menu(self):
        """Kirim sinyal untuk kembali ke menu utama"""
        self.menu_requested.emit()
        self.close()

    # ---------------- Helper ----------------
    def _selected_id(self):
        """Ambil ID asli dari kolom tersembunyi"""
        row = self.table.currentRow()
        if row < 0:
            return None
        id_item = self.table.item(row, 6)
        if not id_item:
            return None
        try:
            return int(id_item.text())
        except ValueError:
            return None

    # ---------------- CRUD ----------------
    def load_data(self):
        """Menampilkan semua data dari tabel transaction_detail"""
        try:
            rows = db.query("""
                SELECT id, transaction_id, clothes_id, qty, price, subtotal
                FROM transaction_detail ORDER BY id ASC
            """)
            self.table.setRowCount(len(rows))
            for r, row in enumerate(rows):
                self.table.setItem(r, 0, QTableWidgetItem(str(r + 1)))
                self.table.setItem(r, 1, QTableWidgetItem(str(row.get("transaction_id") or "")))
                self.table.setItem(r, 2, QTableWidgetItem(str(row.get("clothes_id") or "")))
                self.table.setItem(r, 3, QTableWidgetItem(str(row.get("qty") or "")))
                self.table.setItem(r, 4, QTableWidgetItem(str(row.get("price") or "")))
                self.table.setItem(r, 5, QTableWidgetItem(str(row.get("subtotal") or "")))
                self.table.setItem(r, 6, QTableWidgetItem(str(row["id"])))
            self.table.setColumnHidden(6, True)
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal memuat data:\n{e}")

    def add_item(self):
        """Menambah data detail transaksi"""
        tid_text, ok = QInputDialog.getText(self, "Tambah Detail", "ID Transaksi (wajib):")
        if not ok or not tid_text.strip():
            return
        cid_text, ok = QInputDialog.getText(self, "Tambah Detail", "ID Pakaian (boleh kosong):")
        if not ok:
            return
        qty_text, ok = QInputDialog.getText(self, "Tambah Detail", "Qty:", text="1")
        if not ok:
            return
        price_text, ok = QInputDialog.getText(self, "Tambah Detail", "Harga:", text="0.00")
        if not ok:
            return
        try:
            tid = int(tid_text.strip())
            clothes_id = int(cid_text) if cid_text.strip() else None
            qty = int(qty_text)
            price = float(price_text)
        except ValueError:
            QMessageBox.warning(self, "Input", "ID/Qty/Harga harus angka.")
            return
        try:
            db.execute("""
                INSERT INTO transaction_detail(transaction_id, clothes_id, qty, price)
                VALUES(%s, %s, %s, %s)
            """, (tid, clothes_id, qty, price))
            self.load_data()
            QMessageBox.information(self, "Sukses", "Detail transaksi berhasil ditambahkan.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menambah detail:\n{e}")

    def edit_item(self):
        """Mengedit data detail transaksi"""
        did = self._selected_id()
        if not did:
            QMessageBox.information(self, "Ubah Detail", "Pilih baris terlebih dahulu.")
            return
        row = db.query(
            "SELECT transaction_id, clothes_id, qty, price FROM transaction_detail WHERE id=%s",
            (did,)
        )
        if not row:
            QMessageBox.warning(self, "Ubah Detail", "Data tidak ditemukan.")
            return
        cur = row[0]

        tid_text, ok = QInputDialog.getText(
            self, "Ubah Detail", "ID Transaksi:", text=str(cur.get("transaction_id") or "")
        )
        if not ok or not tid_text.strip():
            return
        cid_text, ok = QInputDialog.getText(
            self, "Ubah Detail", "ID Pakaian:", text=str(cur.get("clothes_id") or "")
        )
        if not ok:
            return
        qty_text, ok = QInputDialog.getText(
            self, "Ubah Detail", "Qty:", text=str(cur.get("qty") or "1")
        )
        if not ok:
            return
        price_text, ok = QInputDialog.getText(
            self, "Ubah Detail", "Harga:", text=str(cur.get("price") or "0.00")
        )
        if not ok:
            return
        try:
            tid = int(tid_text.strip())
            clothes_id = int(cid_text) if cid_text.strip() else None
            qty = int(qty_text)
            price = float(price_text)
        except ValueError:
            QMessageBox.warning(self, "Input", "ID/Qty/Harga harus angka.")
            return
        try:
            db.execute("""
                UPDATE transaction_detail
                SET transaction_id=%s, clothes_id=%s, qty=%s, price=%s
                WHERE id=%s
            """, (tid, clothes_id, qty, price, did))
            self.load_data()
            QMessageBox.information(self, "Sukses", "Detail transaksi berhasil diubah.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal mengubah detail:\n{e}")

    def del_item(self):
        """Menghapus data detail transaksi"""
        did = self._selected_id()
        if not did:
            QMessageBox.information(self, "Hapus Detail", "Pilih baris terlebih dahulu.")
            return
        if QMessageBox.question(
            self,
            "Konfirmasi",
            "Hapus detail terpilih?",
            QMessageBox.Yes | QMessageBox.No
        ) == QMessageBox.Yes:
            try:
                db.execute("DELETE FROM transaction_detail WHERE id=%s", (did,))
                self.load_data()
                QMessageBox.information(self, "Sukses", "Detail transaksi berhasil dihapus.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal menghapus detail:\n{e}")


# ---------------- MAIN ----------------
def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLESHEET)
    w = TransactionDetailWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
