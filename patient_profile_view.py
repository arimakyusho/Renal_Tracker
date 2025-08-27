# patient_profile_view.py
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLabel, QDialogButtonBox, QFrame,
    QHBoxLayout, QGridLayout, QWidget, QPushButton, QGraphicsDropShadowEffect
)
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtCore import Qt, QSize
import qtawesome as qta
from db_manager import get_patient_by_id
from datetime import datetime

class PatientProfileView(QDialog):
    def __init__(self, patient_id, parent=None):
        super().__init__(parent)
        self.patient_id = patient_id
        self.setWindowTitle("Patient Profile")
        self.setMinimumWidth(650)
        self.setStyleSheet("QDialog { background-color: #f8f9fa; }")

        self.setup_ui()
        self.load_profile_data()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        main_layout.addWidget(self.create_header_section())
        main_layout.addWidget(self.create_info_section())
        main_layout.addStretch()
        main_layout.addWidget(self.create_footer())

    def create_header_section(self):
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: white; padding: 20px; border-bottom: 1px solid #dee2e6;")
        header_layout = QHBoxLayout(header_frame)
        
        avatar = QLabel()
        avatar.setPixmap(qta.icon('fa5s.user-circle', color='#adb5bd').pixmap(QSize(64, 64)))
        
        text_layout = QVBoxLayout()
        text_layout.setSpacing(0)
        self.name_label = QLabel("Patient Name")
        self.name_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.id_label = QLabel("Patient ID: #")
        self.id_label.setFont(QFont("Segoe UI", 10))
        self.id_label.setStyleSheet("color: #6c757d;")
        text_layout.addWidget(self.name_label)
        text_layout.addWidget(self.id_label)

        header_layout.addWidget(avatar)
        header_layout.addSpacing(15)
        header_layout.addLayout(text_layout)
        header_layout.addStretch()
        return header_frame

    def create_info_section(self):
        info_container = QWidget()
        layout = QGridLayout(info_container)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(25)

        personal_card = self.create_info_card("Personal Information")
        contact_card = self.create_info_card("Contact Information")
        medical_card = self.create_info_card("Medical Information")
        
        layout.addWidget(personal_card, 0, 0)
        layout.addWidget(contact_card, 0, 1)
        layout.addWidget(medical_card, 1, 0, 1, 2)
        
        return info_container

    def create_info_card(self, title):
        card = QFrame()
        card.setStyleSheet("background-color: white; border-radius: 8px;")
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 2)
        card.setGraphicsEffect(shadow)
        
        card_layout = QVBoxLayout(card)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        title_label.setStyleSheet("color: #007bff; padding: 10px; border-bottom: 1px solid #f0f2f5;")
        
        form = QFormLayout()
        form.setSpacing(15)
        form.setContentsMargins(10, 10, 10, 10)
        form.setLabelAlignment(Qt.AlignLeft)
        
        if not hasattr(self, 'form_layouts'):
            self.form_layouts = {}
        self.form_layouts[title] = form
        
        card_layout.addWidget(title_label)
        card_layout.addLayout(form)
        card_layout.addStretch()
        
        return card

    def create_footer(self):
        footer_frame = QFrame()
        footer_frame.setStyleSheet("background-color: white; border-top: 1px solid #dee2e6; padding: 10px;")
        footer_layout = QHBoxLayout(footer_frame)

        button_box = QDialogButtonBox()
        ok_button = QPushButton("OK")
        ok_button.setFont(QFont("Segoe UI", 10, QFont.Bold))
        ok_button.setCursor(Qt.PointingHandCursor)
        ok_button.setMinimumSize(100, 35)
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #007bff; color: white; border: none; border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        button_box.addButton(ok_button, QDialogButtonBox.AcceptRole)
        button_box.accepted.connect(self.accept)
        
        footer_layout.addStretch()
        footer_layout.addWidget(button_box)
        return footer_frame

    def create_info_row(self, text, icon_name):
        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(10)

        icon_label = QLabel()
        icon_label.setPixmap(qta.icon(icon_name, color='#6c757d').pixmap(QSize(16, 16)))
        icon_label.setFixedWidth(20)

        text_label = QLabel(str(text))
        text_label.setFont(QFont("Segoe UI", 10))
        text_label.setStyleSheet("color: #343a40;")
        text_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        text_label.setWordWrap(True)

        row_layout.addWidget(icon_label)
        row_layout.addWidget(text_label)
        row_layout.addStretch()
        
        return row_widget

    def calculate_age(self, dob_string):
        try:
            dob = datetime.strptime(dob_string, "%Y-%m-%d").date()
            today = datetime.today().date()
            return f"{today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))} years"
        except (ValueError, TypeError): return "N/A"

    def load_profile_data(self):
        patient = get_patient_by_id(self.patient_id)
        if not patient:
            self.name_label.setText("Error")
            self.id_label.setText("Could not load patient data.")
            return
        
        self.name_label.setText(patient[1])
        self.id_label.setText(f"Patient ID: #{patient[0]} | Registered on: {patient[9]}")

        personal_form = self.form_layouts["Personal Information"]
        personal_form.addRow("Date of Birth:", self.create_info_row(patient[2], "fa5s.birthday-cake"))
        personal_form.addRow("Age:", self.create_info_row(self.calculate_age(patient[2]), "fa5s.hashtag"))
        personal_form.addRow("Gender:", self.create_info_row(patient[3], "fa5s.venus-mars"))
        personal_form.addRow("Marital Status:", self.create_info_row(patient[5], "fa5s.ring"))
        personal_form.addRow("Patient Status:", self.create_info_row(patient[10], "fa5s.heartbeat"))
        
        contact_form = self.form_layouts["Contact Information"]
        contact_form.addRow("Address:", self.create_info_row(patient[6], "fa5s.map-marker-alt"))
        contact_form.addRow("Contact No:", self.create_info_row(patient[4], "fa5s.phone"))
        contact_form.addRow("Emergency Contact:", self.create_info_row(patient[7], "fa5s.user-friends"))
        contact_form.addRow("Emergency Hotline:", self.create_info_row(patient[8], "fa5s.phone-volume"))

        medical_form = self.form_layouts["Medical Information"]
        medical_form.addRow("Diagnosis:", self.create_info_row(patient[11], "fa5s.notes-medical"))
        medical_form.addRow("Attending Physician:", self.create_info_row(patient[12], "fa5s.user-md"))