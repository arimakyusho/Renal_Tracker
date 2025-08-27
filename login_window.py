# login_window.py
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QCheckBox
)
from PyQt5.QtGui import QIcon, QFont, QPixmap
from PyQt5.QtCore import Qt
from db_manager import validate_user, log_activity

class LoginWindow(QWidget):
    def __init__(self, on_success):
        super().__init__()
        self.on_success = on_success
        self.setWindowTitle("Login - Renal Tracker Pro")
        self.setWindowIcon(QIcon("logo.png"))
        self.setFixedSize(420, 550)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(15)
        layout.setAlignment(Qt.AlignTop)
        
        logo_label = QLabel()
        pixmap = QPixmap("logo.png").scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        logo_label.setPixmap(pixmap)
        logo_label.setAlignment(Qt.AlignCenter)
        
        title_label = QLabel("Welcome Back")
        title_label.setObjectName("title_label")
        title_label.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)

        subtitle_label = QLabel("Please log in to continue")
        subtitle_label.setObjectName("subtitle_label")
        subtitle_label.setFont(QFont("Segoe UI", 11))
        subtitle_label.setAlignment(Qt.AlignCenter)
        
        self.username_input = QLineEdit(placeholderText="Username")
        self.password_input = QLineEdit(placeholderText="Password", echoMode=QLineEdit.Password)
        
        self.show_password_check = QCheckBox("Show password")
        forgot_password_btn = QPushButton("Forgot password?")
        forgot_password_btn.setFlat(True)
        forgot_password_btn.clicked.connect(self.forgot_password_clicked)
        
        options_layout = QHBoxLayout()
        options_layout.addWidget(self.show_password_check)
        options_layout.addStretch()
        options_layout.addWidget(forgot_password_btn)
        
        login_button = QPushButton("Login")
        login_button.setMinimumHeight(45)
        login_button.clicked.connect(self.handle_login)

        layout.addWidget(logo_label)
        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        layout.addSpacing(20)
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addLayout(options_layout)
        layout.addWidget(login_button)
        layout.addStretch()

        self.show_password_check.stateChanged.connect(lambda state: self.password_input.setEchoMode(QLineEdit.Normal if state else QLineEdit.Password))

    def handle_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        role = validate_user(username, password)
        if role:
            log_activity(username, "Logged In")
            self.on_success(username, role)
            self.close()
        else:
            QMessageBox.critical(self, "Login Failed", "Invalid username or password.")
    
    def forgot_password_clicked(self):
        QMessageBox.information(self, "Feature not available", "Please contact the administrator.")