# dashboard_window.py
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QStackedWidget, QGridLayout, QLineEdit, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QGraphicsDropShadowEffect
)
from PyQt5.QtGui import QIcon, QFont, QPixmap, QColor
from PyQt5.QtCore import Qt, QTimer, QDateTime, QSize
import qtawesome as qta
from user_management_page import UserManagementPage
from patients_page import PatientsPage
from my_profile_page import MyProfilePage
from reports_page import ReportsPage
from settings_page import SettingsPage
from db_manager import (
    count_patients, get_setting, 
    get_recent_activity, log_activity, get_user_by_username
)

class DashboardWindow(QWidget):
    def __init__(self, username, role, on_logout, theme_manager):
        super().__init__()
        self.username = username
        self.role = role.lower()
        self.on_logout = on_logout
        self.theme_manager = theme_manager
        
        user_details = get_user_by_username(self.username)
        self.full_name = user_details[1] if user_details else self.username

        if self.role == 'staff nurse': self.display_full_name = f"{self.full_name}, RN"
        elif self.role == 'doctor': self.display_full_name = f"{self.full_name}, MD"
        else: self.display_full_name = self.full_name

        self.setWindowTitle("Renal Tracker Pro")
        self.setWindowIcon(QIcon("logo.png"))
        self.setMinimumSize(1280, 850)
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(self.create_sidebar())
        main_layout.addWidget(self.create_content_area())
        self.menu_buttons["Dashboard"].click()

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(10)

        title_area = QWidget()
        title_area.setStyleSheet("background-color: transparent;")
        title_layout = QVBoxLayout(title_area)
        title_layout.setAlignment(Qt.AlignCenter)
        title_layout.setSpacing(10)
        logo = QLabel()
        logo.setPixmap(QPixmap("logo.png").scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo.setAlignment(Qt.AlignCenter)
        title = QLabel("Renal Tracker Pro")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setObjectName("title_label")
        title.setAlignment(Qt.AlignCenter)
        
        self.welcome_label = QLabel(f"Welcome, {self.display_full_name}")
        self.welcome_label.setFont(QFont("Segoe UI", 10))
        self.welcome_label.setObjectName("subtitle_label")
        self.welcome_label.setAlignment(Qt.AlignCenter)

        title_layout.addWidget(logo)
        title_layout.addWidget(title)
        title_layout.addWidget(self.welcome_label)
        
        self.menu_buttons = {}
        icon_map = {"Dashboard": "fa5s.chart-bar", "Patients": "fa5s.users", "Appointments": "fa5s.calendar-alt", "Reports": "fa5s.file-alt", "User Management": "fa5s.user-cog", "Settings": "fa5s.cog", "My Profile": "fa5s.user-circle", "Logout": "fa5s.sign-out-alt"}
        
        self.page_map = {"Dashboard": 0, "Patients": 1, "Appointments": 2, "Reports": 3}
        page_index_counter = 4

        menu_items = ["Dashboard", "Patients", "Appointments", "Reports"]
        if self.role == 'admin': 
            menu_items.append("User Management")
            self.page_map["User Management"] = page_index_counter
            page_index_counter += 1
        
        menu_items.append("My Profile")
        self.page_map["My Profile"] = page_index_counter
        page_index_counter += 1

        menu_items.append("Settings")
        self.page_map["Settings"] = page_index_counter

        action_items = ["My Profile", "Settings"]

        for text in menu_items:
            btn = self.create_menu_button(text, icon_map.get(text), is_page=True)
            self.menu_buttons[text] = btn
        
        self.logout_btn = self.create_menu_button("Logout", icon_map.get("Logout"), is_page=False)
        self.logout_btn.clicked.connect(self.logout)
        
        sidebar_layout.addWidget(title_area)
        sidebar_layout.addSpacing(30)
        for text in self.page_map.keys():
            if text in self.menu_buttons and text not in action_items:
                sidebar_layout.addWidget(self.menu_buttons[text])
        
        sidebar_layout.addStretch()
        
        for text in action_items:
            sidebar_layout.addWidget(self.menu_buttons[text])

        sidebar_layout.addWidget(self.logout_btn)
        return sidebar

    def create_menu_button(self, text, icon_name, is_page=True):
        btn = QPushButton(f"  {text}")
        if icon_name:
            icon = qta.icon(icon_name, color='#34495e', color_active='#ffffff', color_disabled='#9e9e9e')
            btn.setIcon(icon)
            btn.setIconSize(QSize(20, 20))
        btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        if is_page:
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
        btn.setFixedHeight(45)
        btn.setCursor(Qt.PointingHandCursor)
        if is_page:
            btn.clicked.connect(self.switch_page)
        return btn

    def create_content_area(self):
        content_area = QWidget()
        self.content_layout = QVBoxLayout(content_area)
        self.content_layout.setContentsMargins(30, 20, 30, 30)
        top_bar = QHBoxLayout()
        title_vbox = QVBoxLayout()
        title_vbox.setSpacing(0)
        self.page_title = QLabel("Dashboard")
        self.page_title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        time_label = QLabel()
        time_label.setFont(QFont("Segoe UI", 11))
        timer = QTimer(self)
        timer.timeout.connect(lambda: time_label.setText(QDateTime.currentDateTime().toString("dddd, MMMM d, yyyy")))
        timer.start(1000 * 60)
        time_label.setText(QDateTime.currentDateTime().toString("dddd, MMMM d, yyyy"))
        title_vbox.addWidget(self.page_title)
        title_vbox.addWidget(time_label)
        search_bar = QLineEdit()
        search_bar.setPlaceholderText("Search Patients...")
        search_bar.setMinimumHeight(35)
        search_bar.setFixedWidth(300)
        top_bar.addLayout(title_vbox)
        top_bar.addStretch()
        top_bar.addWidget(search_bar)
        
        self.page_stack = QStackedWidget()
        self.dashboard_page = self.create_dashboard_home_page()
        self.patients_page = PatientsPage(current_user=self.username, current_user_role=self.role) 
        self.reports_page = ReportsPage(current_user=self.username)
        search_bar.textChanged.connect(self.patients_page.search)
        
        self.page_stack.addWidget(self.dashboard_page)
        self.page_stack.addWidget(self.patients_page)
        self.page_stack.addWidget(QLabel("Appointments Page Content", alignment=Qt.AlignCenter))
        self.page_stack.addWidget(self.reports_page)
        if self.role == 'admin': 
            self.page_stack.addWidget(UserManagementPage(current_user=self.username))
        self.page_stack.addWidget(MyProfilePage(self.username))
        self.page_stack.addWidget(SettingsPage(self.theme_manager))
        
        self.content_layout.addLayout(top_bar)
        self.content_layout.addSpacing(20)
        self.content_layout.addWidget(self.page_stack)
        return content_area
    
    def create_dashboard_home_page(self):
        home_page = QWidget()
        layout = QGridLayout(home_page)
        layout.setSpacing(25)
        inst_name = QLabel("Bauan Doctors General Hospital")
        inst_name.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.stat_labels = {}
        stats_to_create = { "Total Patients": "fa5s.users", "In-Patients": "fa5s.procedures", "Outpatients": "fa5s.walking", "Available Slots": "fa5s.check-circle", "Reports Generated (Today)": "fa5s.file-alt" }
        positions = [(1, 0), (1, 1), (1, 2), (2, 0), (2, 1)]
        for position, (title, icon_name) in zip(positions, stats_to_create.items()):
            value_label, card = self.create_stat_card(title, "0", icon_name)
            self.stat_labels[title] = value_label
            layout.addWidget(card, *position)
        if self.role == 'admin':
            log_frame = QFrame()
            log_layout = QVBoxLayout(log_frame)
            log_layout.setContentsMargins(0, 0, 0, 0)
            log_layout.addWidget(QLabel("Recent Staff Activity", font=QFont("Segoe UI", 12, QFont.Bold)))
            self.activity_table = QTableWidget()
            self.activity_table.setColumnCount(3)
            self.activity_table.setHorizontalHeaderLabels(["Staff", "Action", "Timestamp"])
            self.activity_table.setEditTriggers(QTableWidget.NoEditTriggers)
            self.activity_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
            log_layout.addWidget(self.activity_table)
            layout.addWidget(log_frame, 3, 0, 1, 3)
        layout.addWidget(inst_name, 0, 0, 1, 3)
        return home_page
        
    def create_stat_card(self, title, value, icon_name):
        card = QFrame()
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 2)
        card.setGraphicsEffect(shadow)
        layout = QHBoxLayout(card)
        icon_label = QLabel()
        icon_label.setPixmap(qta.icon(icon_name, color='#007bff').pixmap(QSize(40, 40)))
        text_layout = QVBoxLayout()
        value_label = QLabel(value)
        value_label.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 10))
        text_layout.addWidget(value_label)
        text_layout.addWidget(title_label)
        layout.addWidget(icon_label)
        layout.addLayout(text_layout)
        return value_label, card

    def refresh_dashboard(self):
        try:
            total_patients = count_patients()
            total_slots_str = get_setting('total_patient_slots')
            total_slots = int(total_slots_str) if total_slots_str and total_slots_str.isdigit() else 0
            self.stat_labels["Total Patients"].setText(str(total_patients))
            self.stat_labels["In-Patients"].setText(str(count_patients(patient_type='In-patient')))
            self.stat_labels["Outpatients"].setText(str(count_patients(patient_type='Outpatient')))
            self.stat_labels["Available Slots"].setText(str(total_slots - total_patients))
            if self.role == 'admin':
                self.activity_table.setRowCount(0)
                recent_activity = get_recent_activity()
                for row, data in enumerate(recent_activity):
                    self.activity_table.insertRow(row)
                    for col, item in enumerate(data):
                        self.activity_table.setItem(row, col, QTableWidgetItem(str(item)))
        except Exception as e:
            print(f"Error refreshing dashboard: {e}")

    def switch_page(self):
        sender = self.sender()
        if not sender.isCheckable(): return
        text = sender.text().strip()
        self.page_title.setText(text)
        if text == "Dashboard":
            self.refresh_dashboard()
        target_index = self.page_map.get(text, 0)
        self.page_stack.setCurrentIndex(target_index)

    def logout(self):
        log_activity(self.username, "Logged Out")
        self.close()
        self.on_logout()