# settings_page.py
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QRadioButton,
    QPushButton, QMessageBox, QLabel
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from db_manager import get_setting, save_setting

class SettingsPage(QWidget):
    def __init__(self, theme_manager):
        super().__init__()
        self.theme_manager = theme_manager
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignTop)
        layout.setContentsMargins(20, 20, 20, 20)
        
        theme_group = QGroupBox("Application Theme")
        theme_group.setFont(QFont("Segoe UI", 12, QFont.Bold))
        
        theme_layout = QVBoxLayout()
        self.light_mode_radio = QRadioButton("Light Mode")
        self.dark_mode_radio = QRadioButton("Dark Mode")
        
        current_theme = get_setting('theme')
        if current_theme == 'Dark':
            self.dark_mode_radio.setChecked(True)
        else:
            self.light_mode_radio.setChecked(True)
            
        theme_layout.addWidget(self.light_mode_radio)
        theme_layout.addWidget(self.dark_mode_radio)
        theme_group.setLayout(theme_layout)
        
        save_btn = QPushButton("Apply Theme")
        save_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        save_btn.setFixedWidth(150)
        save_btn.clicked.connect(self.save_and_apply_theme)

        layout.addWidget(theme_group)
        layout.addWidget(save_btn)
        layout.addStretch()

    def save_and_apply_theme(self):
        theme = 'Dark' if self.dark_mode_radio.isChecked() else 'Light'
        save_setting('theme', theme)
        self.theme_manager.set_theme(theme) # Instantly apply the new theme
        QMessageBox.information(self, "Theme Updated", "The theme has been updated instantly.")