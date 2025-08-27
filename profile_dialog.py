# profile_dialog.py
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QMessageBox, QLabel
)
from PyQt5.QtGui import QFont
from db_manager import get_user_by_username, update_user

class ProfileDialog(QDialog):
    def __init__(self, username, parent=None):
        super().__init__(parent)
        self.username = username
        self.setWindowTitle("Edit My Profile")
        self.setFixedSize(400, 350)
        
        self.setup_ui()
        self.load_user_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        input_style = """
            QLineEdit {
                border: 1px solid #ced4da;
                border-radius: 8px;
                padding: 8px;
                background-color: #f8f9fa;
                min-height: 20px;
            }
        """
        
        self.user_id = None # To store the user's ID
        self.full_name_input = QLineEdit()
        self.username_input = QLineEdit()
        self.id_number_input = QLineEdit()
        self.new_password_input = QLineEdit()
        self.new_password_input.setEchoMode(QLineEdit.Password)
        self.new_password_input.setPlaceholderText("Leave blank to keep current password")
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setPlaceholderText("Confirm new password")

        for widget in [self.full_name_input, self.username_input, self.id_number_input,
                       self.new_password_input, self.confirm_password_input]:
            widget.setStyleSheet(input_style)

        form_layout.addRow("Full Name:", self.full_name_input)
        form_layout.addRow("Username:", self.username_input)
        form_layout.addRow("Staff/Dr ID:", self.id_number_input)
        form_layout.addRow("New Password:", self.new_password_input)
        form_layout.addRow("Confirm Password:", self.confirm_password_input)

        save_btn = QPushButton("Save Changes")
        save_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        save_btn.setStyleSheet("background-color: #007bff; color: white; padding: 10px; border-radius: 8px;")
        save_btn.clicked.connect(self.save_changes)

        layout.addLayout(form_layout)
        layout.addWidget(save_btn)

    def load_user_data(self):
        user_data = get_user_by_username(self.username)
        if user_data:
            self.user_id = user_data[0]
            self.full_name_input.setText(user_data[1])
            self.username_input.setText(user_data[2])
            id_number = user_data[4]
            self.id_number_input.setText(id_number if id_number else "")
            
            # Disable ID number field if it's not applicable
            if user_data[3] not in ["Staff Nurse", "Doctor"]:
                self.id_number_input.setEnabled(False)

    def save_changes(self):
        new_password = self.new_password_input.text()
        confirm_password = self.confirm_password_input.text()

        if new_password != confirm_password:
            QMessageBox.warning(self, "Password Mismatch", "The new passwords do not match.")
            return

        full_name = self.full_name_input.text()
        new_username = self.username_input.text()
        id_number = self.id_number_input.text()

        if not (full_name and new_username):
            QMessageBox.warning(self, "Input Error", "Full Name and Username cannot be empty.")
            return

        # Fetch original role, since users can't change their own role
        original_role = get_user_by_username(self.username)[3]

        if update_user(self.user_id, full_name, new_username, original_role, id_number, new_password if new_password else None):
            QMessageBox.information(self, "Success", "Your profile has been updated.")
            # If username was changed, update the main window's username
            if self.username != new_username:
                self.parent().username = new_username
            self.accept() # Close the dialog
        else:
            QMessageBox.critical(self, "Error", "Could not update profile. The new username may already be in use.")