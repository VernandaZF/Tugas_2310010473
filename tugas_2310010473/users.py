#!/usr/bin/env python3
# users.py - CRUD untuk tabel users (password di-hash SHA256)
import sys
import os
import hashlib
from PySide6 import QtWidgets, QtUiTools
from PySide6.QtCore import QFile, Signal
from PySide6.QtWidgets import (
    QMainWindow, QTableWidget, QPushButton, QTableWidgetItem,
    QMessageBox, QInputDialog, QLineEdit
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


# ---------------- USERS WINDOW ----------------
SCOPES = ("admin", "karyawan")


class UsersWindow(QMainWindow):
    menu_requested = Signal()  # sinyal untuk kembali ke Main Menu

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pengguna - (Khusus admin dan karyawan)")
        self.resize(900, 600)

        # Load UI
        self.ui = load_ui("users.ui")

        # Ambil komponen dari UI
        self.table = self.ui.findChild(QTableWidget, "tableUsers")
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
            ["No", "Nama", "Username", "Password (hash)", "Peran", "Dibuat", "Diubah", "ID_DB"]
        )

        # Hubungkan tombol CRUD
        self.btnRefresh.clicked.connect(self.load_data)
        self.btnAdd.clicked.connect(self.add_user)
        self.btnEdit.clicked.connect(self.edit_user)
        self.btnDelete.clicked.connect(self.del_user)

        self.setCentralWidget(self.ui)
        self.load_data()

    def back_to_menu(self):
        """Kirim sinyal ke Main Menu"""
        self.menu_requested.emit()
        self.close()

    # ---------------- Helper ----------------
    def _selected_id(self):
        """Ambil ID asli dari kolom tersembunyi"""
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
        """Menampilkan data users"""
        try:
            rows = db.query(
                "SELECT id, name, username, password, scope, created_at, updated_at "
                "FROM users ORDER BY id ASC"
            )
            self.table.setRowCount(len(rows))
            for r, row in enumerate(rows):
                self.table.setItem(r, 0, QTableWidgetItem(str(r + 1)))
                self.table.setItem(r, 1, QTableWidgetItem(row["name"]))
                self.table.setItem(r, 2, QTableWidgetItem(row["username"]))
                self.table.setItem(r, 3, QTableWidgetItem(row["password"]))
                self.table.setItem(r, 4, QTableWidgetItem(row["scope"]))
                self.table.setItem(r, 5, QTableWidgetItem(str(row["created_at"])))
                self.table.setItem(r, 6, QTableWidgetItem(str(row["updated_at"])))
                self.table.setItem(r, 7, QTableWidgetItem(str(row["id"])))
            self.table.setColumnHidden(7, True)
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal memuat data:\n{e}")

    def add_user(self):
        """Menambah pengguna baru"""
        name, ok = QInputDialog.getText(self, "Tambah Pengguna", "Nama:")
        if not ok or not name.strip():
            return
        username, ok = QInputDialog.getText(self, "Tambah Pengguna", "Username:")
        if not ok or not username.strip():
            return
        password, ok = QInputDialog.getText(self, "Tambah Pengguna", "Password:", QLineEdit.Password)
        if not ok or not password:
            return
        scope, ok = QInputDialog.getItem(self, "Tambah Pengguna", "Peran:", SCOPES, 1, False)
        if not ok:
            return

        pw_hash = hashlib.sha256(password.encode()).hexdigest()
        try:
            db.execute(
                "INSERT INTO users(name, username, password, scope) VALUES(%s, %s, %s, %s)",
                (name.strip(), username.strip(), pw_hash, scope)
            )
            self.load_data()
            QMessageBox.information(self, "Sukses", "Pengguna berhasil ditambahkan.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menambah pengguna:\n{e}")

    def edit_user(self):
        """Mengubah data pengguna"""
        uid = self._selected_id()
        if not uid:
            QMessageBox.information(self, "Ubah Pengguna", "Pilih baris terlebih dahulu.")
            return
        row = db.query("SELECT name, username, scope FROM users WHERE id=%s", (uid,))
        if not row:
            QMessageBox.warning(self, "Ubah Pengguna", "Data tidak ditemukan.")
            return
        cur = row[0]

        name, ok = QInputDialog.getText(self, "Ubah Pengguna", "Nama:", text=cur["name"] or "")
        if not ok or not name.strip():
            return
        username, ok = QInputDialog.getText(self, "Ubah Pengguna", "Username:", text=cur["username"] or "")
        if not ok or not username.strip():
            return
        scope, ok = QInputDialog.getItem(self, "Ubah Pengguna", "Peran:", SCOPES, SCOPES.index(cur["scope"]), False)
        if not ok:
            return

        change_pw = QMessageBox.question(
            self, "Ubah Password", "Ubah password juga?",
            QMessageBox.Yes | QMessageBox.No
        )
        try:
            if change_pw == QMessageBox.Yes:
                pw, ok = QInputDialog.getText(
                    self, "Ubah Password", "Password baru:", QLineEdit.Password
                )
                if not ok or not pw:
                    return
                pw_hash = hashlib.sha256(pw.encode()).hexdigest()
                db.execute(
                    "UPDATE users SET name=%s, username=%s, scope=%s, password=%s WHERE id=%s",
                    (name.strip(), username.strip(), scope, pw_hash, uid)
                )
            else:
                db.execute(
                    "UPDATE users SET name=%s, username=%s, scope=%s WHERE id=%s",
                    (name.strip(), username.strip(), scope, uid)
                )
            self.load_data()
            QMessageBox.information(self, "Sukses", "Data pengguna berhasil diubah.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal mengubah pengguna:\n{e}")

    def del_user(self):
        """Menghapus pengguna"""
        uid = self._selected_id()
        if not uid:
            QMessageBox.information(self, "Hapus Pengguna", "Pilih baris terlebih dahulu.")
            return
        if QMessageBox.question(
            self, "Konfirmasi", "Hapus pengguna terpilih?",
            QMessageBox.Yes | QMessageBox.No
        ) == QMessageBox.Yes:
            try:
                db.execute("DELETE FROM users WHERE id=%s", (uid,))
                self.load_data()
                QMessageBox.information(self, "Sukses", "Pengguna berhasil dihapus.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal menghapus pengguna:\n{e}")


# ---------------- MAIN ----------------
def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLESHEET)
    w = UsersWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
