# add_lab_entry_dialog.py
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QScrollArea, QWidget, QLabel, QFrame
)
from PyQt5.QtGui import QFont

class AddLabEntryDialog(QDialog):
    def __init__(self, test_sections, parent=None):
        super().__init__(parent)
        self.test_sections = test_sections
        self.inputs = {}
        
        self.setWindowTitle("Add New Lab Entry")
        self.setMinimumSize(500, 600)

        main_layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel("Enter Lab Values (timestamp will be added automatically)")
        title_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        
        # Scroll area for all the test inputs
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        
        input_style = "QLineEdit { border: 1px solid #ccc; border-radius: 4px; padding: 5px; }"

        for section, tests in self.test_sections.items():
            section_label = QLabel(section)
            section_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
            section_label.setStyleSheet("margin-top: 10px; color: #007bff;")
            form_layout.addWidget(section_label)
            
            line = QFrame()
            line.setFrameShape(QFrame.HLine)
            line.setFrameShadow(QFrame.Sunken)
            form_layout.addWidget(line)
            
            section_form = QFormLayout()
            for test_name in tests:
                line_edit = QLineEdit()
                line_edit.setStyleSheet(input_style)
                section_form.addRow(test_name, line_edit)
                self.inputs[test_name] = line_edit
            form_layout.addLayout(section_form)

        scroll_area.setWidget(form_widget)
        
        save_btn = QPushButton("Save Lab Entry")
        save_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        save_btn.setStyleSheet("background-color: #28a745; color: white; padding: 10px; border-radius: 8px;")
        save_btn.clicked.connect(self.accept)
        
        main_layout.addWidget(title_label)
        main_layout.addWidget(scroll_area)
        main_layout.addWidget(save_btn)

    def get_results(self):
        results = {}
        for test_name, line_edit in self.inputs.items():
            value = line_edit.text().strip()
            if value: # Only include fields that have a value
                results[test_name] = value
        return results