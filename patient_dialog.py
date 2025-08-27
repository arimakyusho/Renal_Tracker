# patient_dialog.py
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QMessageBox, QLabel, QComboBox, QDateEdit, QHBoxLayout,
    QFrame, QWidget
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import QDate, Qt, QSize
import qtawesome as qta
from db_manager import add_patient, update_patient, get_patient_by_id
from datetime import datetime

class PatientDialog(QDialog):
    def __init__(self, patient_id=None, parent=None):
        super().__init__(parent)
        self.patient_id = patient_id
        
        title = "Edit Patient Details" if self.patient_id else "Add New Patient"
        self.setWindowTitle(title)
        
        self.setMinimumWidth(600)
        self.setStyleSheet("QDialog { background-color: #f8f9fa; }")
        
        self.setup_ui()
        if self.patient_id:
            self.load_patient_data()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)

        personal_group, personal_layout = self.create_group_box("Personal Information")
        contact_group, contact_layout = self.create_group_box("Contact Information")
        medical_group, medical_layout = self.create_group_box("Medical Information")
        
        input_style = "QLineEdit, QComboBox, QDateEdit { border: 1px solid #ced4da; border-radius: 6px; padding: 8px; font-size: 10pt; }"
        
        self.full_name_input = QLineEdit()
        self.patient_type_combo = QComboBox()
        self.patient_type_combo.addItems(["In-patient", "Outpatient"])
        self.dob_input = QDateEdit(calendarPopup=True, displayFormat="yyyy-MM-dd")
        self.age_label = QLabel("0 years")
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["Male", "Female", "Other"])
        self.marital_status_combo = QComboBox()
        self.marital_status_combo.addItems(["Single", "Married", "Divorced", "Widowed"])
        self.dob_input.dateChanged.connect(self.update_age)
        
        self.address_input = QLineEdit()
        self.contact_input = QLineEdit()
        self.ec_person_input = QLineEdit()
        self.ec_hotline_input = QLineEdit()
        
        self.diagnosis_input = QLineEdit()
        self.physician_input = QLineEdit()
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Active", "Deceased"])
        
        for widget in [self.full_name_input, self.patient_type_combo, self.dob_input, self.gender_combo, self.marital_status_combo, self.address_input, self.contact_input, self.ec_person_input, self.ec_hotline_input, self.diagnosis_input, self.physician_input, self.status_combo]:
            widget.setStyleSheet(input_style)

        personal_layout.addRow("Full Name:", self.full_name_input)
        personal_layout.addRow("Patient Type:", self.patient_type_combo)
        personal_layout.addRow("Date of Birth:", self.dob_input)
        personal_layout.addRow("Age:", self.age_label)
        personal_layout.addRow("Gender:", self.gender_combo)
        personal_layout.addRow("Marital Status:", self.marital_status_combo)
        
        contact_layout.addRow("Address:", self.address_input)
        contact_layout.addRow("Contact No:", self.contact_input)
        contact_layout.addRow("Emergency Contact:", self.ec_person_input)
        contact_layout.addRow("Emergency Hotline:", self.ec_hotline_input)
        
        medical_layout.addRow("Diagnosis:", self.diagnosis_input)
        medical_layout.addRow("Attending Physician:", self.physician_input)
        medical_layout.addRow("Status:", self.status_combo)

        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        save_btn.setIcon(qta.icon('fa5s.save', color='white'))
        save_btn.setStyleSheet("background-color: #007bff; color: white; padding: 10px 25px; border-radius: 8px;")
        save_btn.clicked.connect(self.save_patient)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        cancel_btn.setStyleSheet("background-color: #6c757d; color: white; padding: 10px 25px; border-radius: 8px;")
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)

        main_layout.addWidget(personal_group)
        main_layout.addWidget(contact_group)
        main_layout.addWidget(medical_group)
        main_layout.addLayout(button_layout)

    def create_group_box(self, title):
        box = QFrame()
        box.setStyleSheet("background-color: white; border-radius: 8px;")
        layout = QVBoxLayout(box)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        title_label.setStyleSheet("color: #34495e; padding-bottom: 5px; border-bottom: 2px solid #f0f2f5;")
        
        # --- THIS IS THE FIX: ADD THE FORM LAYOUT TO THE BOX ---
        form_layout = QFormLayout()
        
        layout.addWidget(title_label)
        layout.addLayout(form_layout) # Add the form layout to the group box
        
        return box, form_layout # Return both the box and its form layout

    def update_age(self):
        dob = self.dob_input.date().toPyDate()
        today = datetime.today().date()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        self.age_label.setText(f"{age} years")

    def load_patient_data(self):
        patient = get_patient_by_id(self.patient_id)
        if not patient: return
        
        self.full_name_input.setText(patient[1])
        self.dob_input.setDate(QDate.fromString(patient[2], "yyyy-MM-dd"))
        self.gender_combo.setCurrentText(patient[3])
        self.contact_input.setText(patient[4])
        self.marital_status_combo.setCurrentText(patient[5])
        self.address_input.setText(patient[6])
        self.ec_person_input.setText(patient[7])
        self.ec_hotline_input.setText(patient[8])
        self.status_combo.setCurrentText(patient[10])
        self.diagnosis_input.setText(patient[11])
        self.physician_input.setText(patient[12])
        self.patient_type_combo.setCurrentText(patient[13])
        self.update_age()

    def save_patient(self):
        full_name = self.full_name_input.text()
        if not full_name:
            QMessageBox.warning(self, "Input Error", "Full Name is required.")
            return

        dob = self.dob_input.date().toString("yyyy-MM-dd")
        gender = self.gender_combo.currentText()
        contact = self.contact_input.text()
        marital_status = self.marital_status_combo.currentText()
        address = self.address_input.text()
        ec_person = self.ec_person_input.text()
        ec_hotline = self.ec_hotline_input.text()
        status = self.status_combo.currentText()
        diagnosis = self.diagnosis_input.text()
        physician = self.physician_input.text()
        patient_type = self.patient_type_combo.currentText()
        
        if self.patient_id:
            update_patient(self.patient_id, full_name, dob, gender, contact, marital_status, address, ec_person, ec_hotline, status, diagnosis, physician, patient_type)
        else:
            add_patient(full_name, dob, gender, contact, marital_status, address, ec_person, ec_hotline, diagnosis, physician, patient_type)
        
        self.accept()