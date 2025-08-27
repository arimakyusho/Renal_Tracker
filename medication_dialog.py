# medication_dialog.py
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QDateEdit, QMessageBox, QLabel, QHBoxLayout, QFrame, QWidget
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import QDate, Qt, QSize
import qtawesome as qta

class MedicationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Medication Details")
        self.setFixedSize(550, 320)
        self.setStyleSheet("background-color: #f8f9fa;")
        
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        form_container = QFrame()
        form_container.setStyleSheet("background-color: white; border-radius: 8px;")
        
        layout = QVBoxLayout(form_container)
        form = QFormLayout()
        form.setSpacing(15)
        form.setContentsMargins(20, 20, 20, 20)
        form.setLabelAlignment(Qt.AlignLeft)
        form.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)

        title = QLabel("Add New Medication")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet("color: #343a40; margin-bottom: 10px;")

        # --- CORRECTED STYLESHEET FOR INPUT FIELDS ---
        input_style = """
            QLineEdit { 
                border: 1px solid #ced4da; 
                border-radius: 6px; 
                padding: 0 8px;
                font-size: 10pt;
                min-height: 32px;
            }
        """
        
        self.drug_name_input = QLineEdit()
        self.dosage_input = QLineEdit()
        self.frequency_input = QLineEdit()
        self.end_date_input = QLineEdit()
        self.end_date_input.setPlaceholderText("YYYY-MM-DD (Optional)")
        
        for widget in [self.drug_name_input, self.dosage_input, self.frequency_input, self.end_date_input]:
            widget.setFont(QFont("Segoe UI", 10))
            widget.setStyleSheet(input_style)

        form.addRow(self.create_row_label("Name of Drug", "fa5s.pills"), self.drug_name_input)
        form.addRow(self.create_row_label("Dosage", "fa5s.prescription-bottle"), self.dosage_input)
        form.addRow(self.create_row_label("Frequency", "fa5s.redo"), self.frequency_input)
        form.addRow(self.create_row_label("End Date", "fa5s.calendar-times"), self.end_date_input)
        
        save_btn = QPushButton("Save Medication")
        save_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet("background-color: #007bff; color: white; padding: 10px; border-radius: 8px;")
        save_btn.clicked.connect(self.accept)

        layout.addWidget(title)
        layout.addLayout(form)
        
        main_layout.addWidget(form_container)
        main_layout.addWidget(save_btn)

    def create_row_label(self, text, icon_name):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        icon = QLabel()
        icon.setPixmap(qta.icon(icon_name, color='#6c757d').pixmap(QSize(16, 16)))
        
        label = QLabel(text)
        label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        
        layout.addWidget(icon)
        layout.addWidget(label)
        layout.addStretch()
        
        return widget

    def get_data(self):
        drug_name = self.drug_name_input.text()
        if not drug_name.strip():
            QMessageBox.warning(self, "Input Error", "Name of Drug cannot be empty.")
            return None
            
        return {
            "drug_name": drug_name,
            "dosage": self.dosage_input.text(),
            "frequency": self.frequency_input.text(),
            "end_date": self.end_date_input.text()
        }