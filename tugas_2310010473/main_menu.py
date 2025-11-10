#!/usr/bin/env python3
# main_menu.py - Menu utama Laundry Management System

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QListWidget, QFrame, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Qt
from users import UsersWindow
from customers import CustomersWindow
from clothes import ClothesWindow
from transactions import TransactionsWindow
from transaction_detail import TransactionDetailWindow


class MainMenuWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Laundry Management Mas Amba")
        self.resize(900, 500)
        self.child_window = None  # referensi jendela CRUD

        # ====== Layout utama ======
        main_layout = QHBoxLayout()

        # ====== Panel kiri ======
        self.menu_list = QListWidget()
        self.menu_list.setFixedWidth(250)
        self.menu_list.addItems([
            "Pengguna",
            "Pelanggan",
            "Pakaian",
            "Transaksi",
            "Detail Transaksi"
        ])
        self.menu_list.setStyleSheet("""
            QListWidget {
                background-color: #1A1D23;
                border: none;
                color: #E6E8EC;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 12px;
            }
            QListWidget::item:selected {
                background-color: #2D89EF;
                color: white;
                border-radius: 6px;
            }
        """)
        self.menu_list.currentRowChanged.connect(self.show_info)
        main_layout.addWidget(self.menu_list)

        # ====== Panel kanan ======
        self.info_frame = QFrame()
        self.info_frame.setStyleSheet("background-color: #111317; border-radius: 8px;")
        right_layout = QVBoxLayout()
        right_layout.setAlignment(Qt.AlignTop)

        # ===== Judul =====
        self.title_label = QLabel("MENU UTAMA")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("font-size: 22px; font-weight: bold; margin-top: 40px; margin-bottom: 15px;")
        right_layout.addWidget(self.title_label)

        # ===== Deskripsi =====
        self.desc_label = QLabel("Pilih tabel di sebelah kiri untuk melihat atau mengubah data.")
        self.desc_label.setAlignment(Qt.AlignCenter)
        self.desc_label.setWordWrap(True)
        self.desc_label.setStyleSheet("color: #A0A3A8; font-size: 13px; margin: 0 40px;")
        right_layout.addWidget(self.desc_label)

        right_layout.addSpacerItem(QSpacerItem(20, 80, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # ===== Tombol Buka =====
        self.open_btn = QPushButton("Buka")
        self.open_btn.setFixedWidth(160)
        self.open_btn.setFixedHeight(42)
        self.open_btn.setStyleSheet("""
            QPushButton {
                background-color: #3B4252;
                color: #FFFFFF;
                font-size: 15px;
                font-weight: bold;
                border-radius: 10px;
                border: 1px solid #4C566A;
            }
            QPushButton:hover { background-color: #4C566A; border: 1px solid #88C0D0; }
            QPushButton:pressed { background-color: #2E3440; border: 1px solid #5E81AC; }
        """)
        self.open_btn.clicked.connect(self.open_selected_window)
        right_layout.addWidget(self.open_btn, alignment=Qt.AlignCenter)

        # ===== Tombol Kembali =====
        self.back_btn = QPushButton("Keluar")
        self.back_btn.setFixedWidth(130)
        self.back_btn.setFixedHeight(36)
        self.back_btn.setStyleSheet("""
            QPushButton {
                background-color: #2D89EF;
                color: #FFFFFF;
                font-size: 14px;
                font-weight: bold;
                border-radius: 8px;
                padding: 6px 10px;
                margin-top: 10px;
                border: 1px solid #1C5FB8;
            }
            QPushButton:hover { background-color: #3FA0FF; border: 1px solid #5AAFFF; }
            QPushButton:pressed { background-color: #2475C2; }
        """)
        self.back_btn.clicked.connect(self.close)
        right_layout.addWidget(self.back_btn, alignment=Qt.AlignCenter)

        # ===== Terapkan layout kanan =====
        self.info_frame.setLayout(right_layout)
        main_layout.addWidget(self.info_frame)

        # ===== Set layout utama =====
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # ===== Peta jendela CRUD =====
        self.window_map = {
            0: UsersWindow,
            1: CustomersWindow,
            2: ClothesWindow,
            3: TransactionsWindow,
            4: TransactionDetailWindow
        }

    def show_info(self, index):
        """Ubah deskripsi sesuai item"""
        descriptions = [
            "Kelola data pengguna dan peran mereka dalam sistem.",
            "Lihat dan ubah data pelanggan laundry.",
            "Kelola daftar pakaian dan jenis layanan.",
            "Pantau transaksi pelanggan secara keseluruhan.",
            "Tinjau rincian setiap transaksi secara mendetail."
        ]
        if index >= 0:
            self.title_label.setText(self.menu_list.item(index).text())
            self.desc_label.setText(descriptions[index])
        else:
            self.title_label.setText("MENU UTAMA")
            self.desc_label.setText("Pilih tabel di sebelah kiri untuk melihat atau mengubah data.")

    def open_selected_window(self):
        """Buka jendela CRUD"""
        index = self.menu_list.currentRow()
        if index in self.window_map:
            self.child_window = self.window_map[index]()
            if hasattr(self.child_window, "menu_requested"):
                self.child_window.menu_requested.connect(self.show)
            self.child_window.show()
            self.hide()
