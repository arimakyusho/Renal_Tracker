# theme_manager.py
from PyQt5.QtWidgets import QApplication
from styles import LIGHT_STYLE, DARK_STYLE
from db_manager import get_setting

class ThemeManager:
    def __init__(self):
        self.current_theme = get_setting('theme') or 'Light'

    def apply_theme(self):
        """Applies the current theme to the entire application."""
        app = QApplication.instance()
        if self.current_theme == 'Dark':
            app.setStyleSheet(DARK_STYLE)
        else:
            app.setStyleSheet(LIGHT_STYLE)

    def set_theme(self, theme_name):
        """Sets the new theme and immediately applies it."""
        self.current_theme = theme_name
        self.apply_theme()