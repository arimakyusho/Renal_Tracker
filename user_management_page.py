# user_management_page.py
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QGridLayout, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox, QMessageBox,
    QFormLayout, QDateEdit
)
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtCore import Qt, QDate, QSize
import qtawesome as qta
from db_manager import get_all_users, add_user, update_user, delete_user, get_user_by_id, log_activity

class UserManagementPage(QWidget):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        # --- REMOVED CONFLICTING STYLESHEET ---
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setSpacing(20)

        table_container = QFrame()
        table_layout = QVBoxLayout(table_container)
        
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(5)
        self.users_table.setHorizontalHeaderLabels(["ID", "Full Name", "Username", "Role", "Staff/Dr ID"])
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.users_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.users_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.users_table.itemSelectionChanged.connect(self.load_user_data_to_form)
        
        table_layout.addWidget(QLabel("Current Users", font=QFont("Segoe UI", 12, QFont.Bold)))
        table_layout.addWidget(self.users_table)
        
        form_container = QFrame()
        form_container.setFixedWidth(400)
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(20, 20, 20, 20)
        form_layout.setSpacing(15)

        form_layout.addWidget(QLabel("User Profile Details", font=QFont("Segoe UI", 12, QFont.Bold)))

        self.pic_label = QLabel("No Image")
        self.pic_label.setFixedSize(100, 100)
        self.pic_label.setAlignment(Qt.AlignCenter)
        self.pic_label.setStyleSheet("border: 2px dashed #ccc; border-radius: 50px; color: #aaa;")
        
        self.user_form = QFormLayout()
        
        self.user_id_label = QLabel("(New User)")
        self.full_name_input = QLineEdit()
        self.username_input = QLineEdit()
        self.password_input = QLineEdit(placeholderText="Leave blank to keep unchanged")
        self.role_combo = QComboBox()
        self.role_combo.addItems(["Staff Nurse", "Doctor", "Admin"])
        self.id_number_input = QLineEdit()
        self.birthday_input = QDateEdit(calendarPopup=True)
        self.birthday_input.setDisplayFormat("yyyy-MM-dd")
        self.contact_input = QLineEdit()
        self.email_input = QLineEdit()
        self.position_input = QLineEdit()
        
        self.role_combo.currentTextChanged.connect(self.toggle_id_number_field)

        self.user_form.addRow("Full Name:", self.full_name_input)
        self.user_form.addRow("Username:", self.username_input)
        self.user_form.addRow("New Password:", self.password_input)
        self.user_form.addRow("Role:", self.role_combo)
        self.user_form.addRow("Staff/Dr ID:", self.id_number_input)
        self.user_form.addRow("Birthday:", self.birthday_input)
        self.user_form.addRow("Contact No:", self.contact_input)
        self.user_form.addRow("Email:", self.email_input)
        self.user_form.addRow("Position:", self.position_input)

        buttons_layout = QGridLayout()
        add_btn = QPushButton("Add New User")
        add_btn.clicked.connect(self.add_new_user)
        save_btn = QPushButton("Save Changes")
        save_btn.clicked.connect(self.save_user_changes)
        delete_btn = QPushButton("Delete User")
        delete_btn.setObjectName("delete_button")
        delete_btn.clicked.connect(self.delete_selected_user)
        clear_btn = QPushButton("Clear Form")
        clear_btn.setObjectName("secondary_button")
        clear_btn.clicked.connect(self.clear_form)
        
        buttons_layout.addWidget(add_btn, 0, 0)
        buttons_layout.addWidget(save_btn, 0, 1)
        buttons_layout.addWidget(delete_btn, 1, 0)
        buttons_layout.addWidget(clear_btn, 1, 1)
        
        pic_and_id_layout = QHBoxLayout()
        pic_and_id_layout.addWidget(self.pic_label)
        pic_and_id_layout.addStretch()

        form_layout.addLayout(pic_and_id_layout)
        form_layout.addLayout(self.user_form)
        form_layout.addStretch()
        form_layout.addLayout(buttons_layout)

        layout.addWidget(table_container, 2)
        layout.addWidget(form_container, 3)

        self.populate_users_table()
        self.clear_form()

    def populate_users_table(self):
        self.users_table.setRowCount(0)
        users = get_all_users()
        for row_num, user_data in enumerate(users):
            self.users_table.insertRow(row_num)
            for col_num, data in enumerate(user_data):
                self.users_table.setItem(row_num, col_num, QTableWidgetItem(str(data)))

    def load_user_data_to_form(self):
        selected_rows = self.users_table.selectionModel().selectedRows()
        if not selected_rows:
            return
        
        row = selected_rows[0].row()
        user_id = int(self.users_table.item(row, 0).text())
        
        user_data = get_user_by_id(user_id)
        if not user_data:
            self.clear_form()
            return
        
        self.user_id_label.setText(str(user_data[0]))
        self.full_name_input.setText(user_data[1])
        self.username_input.setText(user_data[2])
        self.role_combo.setCurrentText(user_data[3])
        id_number = user_data[4]
        self.id_number_input.setText(id_number if id_number else "")
        if user_data[5]:
            self.birthday_input.setDate(QDate.fromString(user_data[5], "yyyy-MM-dd"))
        else:
            self.birthday_input.setDate(QDate(2000, 1, 1))
        self.contact_input.setText(user_data[6])
        self.email_input.setText(user_data[7])
        self.position_input.setText(user_data[8])
        self.password_input.clear()

        pic_path = user_data[9]
        if pic_path and os.path.exists(pic_path):
            pixmap = QPixmap(pic_path)
            self.pic_label.setPixmap(pixmap.scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            default_icon = qta.icon('fa5s.user-circle', color='#adb5bd').pixmap(QSize(64, 64))
            self.pic_label.setPixmap(default_icon)

    def toggle_id_number_field(self, role):
        is_staff = (role.lower() in ["staff nurse", "doctor"])
        self.id_number_input.setEnabled(is_staff)
        if not is_staff:
            self.id_number_input.clear()

    def clear_form(self):
        self.user_id_label.setText("(New User)")
        self.full_name_input.clear()
        self.username_input.clear()
        self.password_input.clear()
        self.role_combo.setCurrentIndex(0)
        self.id_number_input.clear()
        self.birthday_input.setDate(QDate(2000, 1, 1))
        self.contact_input.clear()
        self.email_input.clear()
        self.position_input.clear()
        default_icon = qta.icon('fa5s.user-plus', color='#adb5bd').pixmap(QSize(64, 64))
        self.pic_label.setPixmap(default_icon)
        self.users_table.clearSelection()

    def add_new_user(self):
        full_name = self.full_name_input.text()
        username = self.username_input.text()
        password = self.password_input.text()
        role = self.role_combo.currentText()
        id_number = self.id_number_input.text() if self.id_number_input.isEnabled() else None
        
        if not (full_name and username and password):
            QMessageBox.warning(self, "Input Error", "Full Name, Username, and Password are required for new users.")
            return

        if add_user(full_name, username, password, role, id_number):
            log_activity(self.current_user, f"Added new user: {username}")
            QMessageBox.information(self, "Success", "User added successfully.")
            self.populate_users_table()
            self.clear_form()
        else:
            QMessageBox.critical(self, "Database Error", "Username already exists.")

    def save_user_changes(self):
        user_id = self.user_id_label.text()
        if user_id == "(New User)":
            QMessageBox.warning(self, "Selection Error", "Please select a user from the table to update.")
            return
        
        original_data = get_user_by_id(int(user_id))
        pic_path = original_data[9] if original_data else ""
        
        success = update_user(
            int(user_id),
            self.full_name_input.text(),
            self.username_input.text(),
            self.role_combo.currentText(),
            self.id_number_input.text() if self.id_number_input.isEnabled() else None,
            self.birthday_input.date().toString("yyyy-MM-dd"),
            self.contact_input.text(),
            self.email_input.text(),
            self.position_input.text(),
            pic_path,
            self.password_input.text() if self.password_input.text() else None
        )

        if success:
            log_activity(self.current_user, f"Updated profile for user: {self.username_input.text()}")
            QMessageBox.information(self, "Success", "User updated successfully.")
            self.populate_users_table()
            self.clear_form()
        else:
            QMessageBox.critical(self, "Database Error", "Could not update user. Username may already exist.")

    def delete_selected_user(self):
        user_id = self.user_id_label.text()
        if user_id == "(New User)":
            QMessageBox.warning(self, "Selection Error", "Please select a user from the table to delete.")
            return

        reply = QMessageBox.question(self, 'Confirm Deletion', 
                                     f"Are you sure you want to delete user '{self.username_input.text()}'?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            log_activity(self.current_user, f"Deleted user: {self.username_input.text()}")
            delete_user(int(user_id))
            self.populate_users_table()
            self.clear_form()