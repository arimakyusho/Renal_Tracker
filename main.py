# main.py
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from login_window import LoginWindow
from dashboard_window import DashboardWindow
from theme_manager import ThemeManager

class Controller:
    def __init__(self, theme_manager):
        self.login = None
        self.dashboard = None
        self.theme_manager = theme_manager

    def show_login(self):
        self.login = LoginWindow(self.show_dashboard)
        self.login.show()

    def show_dashboard(self, username, role):
        self.dashboard = DashboardWindow(username, role, on_logout=self.show_login, theme_manager=self.theme_manager)
        self.dashboard.show()

def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    
    # --- CORRECTED THEME APPLICATION ---
    # 1. Create the manager
    theme_manager = ThemeManager()
    # 2. Apply the theme to the entire app BEFORE any windows are created
    theme_manager.apply_theme()
    
    controller = Controller(theme_manager)
    controller.show_login()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()