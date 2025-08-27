# my_profile_page.py
import os
import shutil
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QGridLayout, QLineEdit,
    QMessageBox, QDateEdit, QFileDialog
)
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtCore import Qt, QDate, QSize
import qtawesome as qta
from db_manager import get_user_by_username, update_user, log_activity

class MyProfilePage(QWidget):
    def __init__(self, username):
        super().__init__()
        self.username = username
        self.current_pic_path = ""
        # --- REMOVED CONFLICTING STYLESHEET ---
        self.setup_ui()
        self.load_user_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        main_frame = QFrame()
        main_layout = QHBoxLayout(main_frame)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        pic_layout = QVBoxLayout()
        pic_layout.setAlignment(Qt.AlignTop)
        self.pic_label = QLabel("No Image")
        self.pic_label.setFixedSize(150, 150)
        self.pic_label.setAlignment(Qt.AlignCenter)
        self.pic_label.setStyleSheet("border: 2px dashed #ccc; border-radius: 75px; color: #aaa;")
        
        upload_btn = QPushButton("Upload Picture")
        upload_btn.setFont(QFont("Segoe UI", 10))
        upload_btn.clicked.connect(self.upload_picture)
        
        pic_layout.addWidget(self.pic_label)
        pic_layout.addWidget(upload_btn)
        
        form_layout = QGridLayout()
        form_layout.setSpacing(15)
        
        self.user_id_field = None
        self.full_name_input = QLineEdit()
        self.username_input = QLineEdit()
        self.birthday_input = QDateEdit(calendarPopup=True)
        self.birthday_input.setDisplayFormat("yyyy-MM-dd")
        self.contact_input = QLineEdit()
        self.email_input = QLineEdit()
        self.position_input = QLineEdit()
        self.new_password_input = QLineEdit(echoMode=QLineEdit.Password, placeholderText="Leave blank to keep unchanged")
        self.confirm_password_input = QLineEdit(echoMode=QLineEdit.Password, placeholderText="Confirm new password")

        form_layout.addWidget(QLabel("Full Name:"), 0, 0)
        form_layout.addWidget(self.full_name_input, 0, 1)
        form_layout.addWidget(QLabel("Username:"), 1, 0)
        form_layout.addWidget(self.username_input, 1, 1)
        form_layout.addWidget(QLabel("Birthday:"), 2, 0)
        form_layout.addWidget(self.birthday_input, 2, 1)
        form_layout.addWidget(QLabel("Contact No:"), 3, 0)
        form_layout.addWidget(self.contact_input, 3, 1)
        form_layout.addWidget(QLabel("Email Address:"), 4, 0)
        form_layout.addWidget(self.email_input, 4, 1)
        form_layout.addWidget(QLabel("Position:"), 5, 0)
        form_layout.addWidget(self.position_input, 5, 1)
        form_layout.addWidget(QLabel("New Password:"), 6, 0)
        form_layout.addWidget(self.new_password_input, 6, 1)
        form_layout.addWidget(QLabel("Confirm Password:"), 7, 0)
        form_layout.addWidget(self.confirm_password_input, 7, 1)

        save_btn = QPushButton("Save Changes")
        save_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        save_btn.setMinimumHeight(45)
        save_btn.clicked.connect(self.save_changes)

        main_layout.addLayout(pic_layout)
        main_layout.addLayout(form_layout)
        
        layout.addWidget(main_frame)
        layout.addWidget(save_btn, 0, Qt.AlignRight)

    def load_user_data(self):
        user_data = get_user_by_username(self.username)
        if not user_data:
            QMessageBox.critical(self, "Error", "Could not load user data.")
            return
        
        self.user_id_field = user_data[0]
        self.full_name_input.setText(user_data[1])
        self.username_input.setText(user_data[2])
        if user_data[5]:
            self.birthday_input.setDate(QDate.fromString(user_data[5], "yyyy-MM-dd"))
        self.contact_input.setText(user_data[6])
        self.email_input.setText(user_data[7])
        self.position_input.setText(user_data[8])
        
        self.current_pic_path = user_data[9]
        if self.current_pic_path and os.path.exists(self.current_pic_path):
            pixmap = QPixmap(self.current_pic_path)
            self.pic_label.setPixmap(pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            default_icon = qta.icon('fa5s.user-circle', color='#adb5bd').pixmap(QSize(100, 100))
            self.pic_label.setPixmap(default_icon)

    def upload_picture(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Profile Picture", "", "Image Files (*.png *.jpg *.jpeg)")
        if file_path:
            if not os.path.exists("profile_pictures"):
                os.makedirs("profile_pictures")
            
            file_name = os.path.basename(file_path)
            new_path = os.path.join("profile_pictures", file_name)
            shutil.copy(file_path, new_path)
            
            self.current_pic_path = new_path
            pixmap = QPixmap(self.current_pic_path)
            self.pic_label.setPixmap(pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def save_changes(self):
        new_password = self.new_password_input.text()
        confirm_password = self.confirm_password