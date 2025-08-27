# reports_page.py
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QPushButton, QMessageBox, 
    QComboBox, QLabel, QCheckBox, QGroupBox, QHBoxLayout, QLineEdit,
    QListWidget, QListWidgetItem
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QSize
import qtawesome as qta
from pdf_generator import generate_combined_report
from db_manager import log_report_generation, search_patients, get_user_by_username # <-- Import get_user_by_username

class ReportsPage(QWidget):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.current_patient_id = None
        self.current_patient_name = None
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignTop)
        
        title = QLabel("Generate Patient Reports")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("margin-bottom: 10px;")

        search_group = QGroupBox("Find and Select a Patient")
        search_group.setFont(QFont("Segoe UI", 11, QFont.Bold))
        search_layout = QVBoxLayout(search_group)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Type to search for a patient by name...")
        self.search_input.textChanged.connect(self.update_search_results)

        self.search_results_list = QListWidget()
        self.search_results_list.itemClicked.connect(self.on_patient_selected)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_results_list)

        patient_info_layout = QHBoxLayout()
        patient_info_layout.addWidget(QLabel("<b>Selected Patient:</b>", font=QFont("Segoe UI", 11)))
        self.patient_label = QLabel("None")
        self.patient_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.patient_label.setStyleSheet("color: #007bff;")
        patient_info_layout.addWidget(self.patient_label)
        patient_info_layout.addStretch()
        
        options_group = QGroupBox("Report Sections to Include")
        options_group.setFont(QFont("Segoe UI", 11, QFont.Bold))
        options_layout = QVBoxLayout()
        
        self.profile_info = QLabel("<b>Patient Profile</b> will be included automatically (Contact Info Omitted).")
        self.meds_check = QCheckBox("Medications")
        self.labs_check = QCheckBox("Lab Value History")
        self.diags_check = QCheckBox("Diagnostic History")

        for checkbox in [self.meds_check, self.labs_check, self.diags_check]:
            checkbox.setFont(QFont("Segoe UI", 10))
            checkbox.setChecked(True)
            options_layout.addWidget(checkbox)
            
        options_layout.insertWidget(0, self.profile_info)
        options_group.setLayout(options_layout)
        
        self.generate_btn = QPushButton("Generate PDF Report")
        self.generate_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.generate_btn.setStyleSheet("padding: 12px; background-color: #007bff; color: white; border-radius: 8px;")
        self.generate_btn.clicked.connect(self.generate_report)
        self.generate_btn.setEnabled(False)

        layout.addWidget(title)
        layout.addWidget(search_group)
        layout.addLayout(patient_info_layout)
        layout.addWidget(options_group)
        layout.addWidget(self.generate_btn)
        layout.addStretch()

    def update_search_results(self):
        query = self.search_input.text()
        self.search_results_list.clear()
        if len(query) < 2:
            return
        
        patients = search_patients(query)
        for patient_id, full_name, dob, diagnosis, status in patients:
            item = QListWidgetItem(f"{full_name} (ID: {patient_id})")
            item.setData(Qt.UserRole, patient_id)
            self.search_results_list.addItem(item)
    
    def on_patient_selected(self, item):
        self.current_patient_id = item.data(Qt.UserRole)
        self.current_patient_name = item.text().split(' (ID:')[0]
        
        self.patient_label.setText(f"{self.current_patient_name} (ID: {self.current_patient_id})")
        self.generate_btn.setEnabled(True)
        self.search_results_list.clear()
        self.search_input.clear()

    def generate_report(self):
        if self.current_patient_id is None:
            QMessageBox.warning(self, "Selection Error", "Please search for and select a patient first.")
            return

        # --- GET CURRENT USER'S FULL NAME ---
        user_details = get_user_by_username(self.current_user)
        staff_full_name = user_details[1] if user_details else self.current_user
        
        include_meds = self.meds_check.isChecked()
        include_labs = self.labs_check.isChecked()
        include_diags = self.diags_check.isChecked()
        
        file_path = generate_combined_report(
            self.current_patient_id,
            include_meds=include_meds,
            include_labs=include_labs,
            include_diags=include_diags,
            staff_full_name=staff_full_name # Pass the name to the generator
        )
            
        if file_path:
            log_report_generation("Combined Report", self.current_patient_id, self.current_user)
            QMessageBox.information(self, "Success", f"Report generated successfully!\n\nSaved to: {os.path.abspath(file_path)}")
        else:
            QMessageBox.critical(self, "Error", "Could not generate the report.")