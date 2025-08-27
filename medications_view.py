# medications_view.py
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QPushButton, QMessageBox, QTableWidget, 
    QTableWidgetItem, QHeaderView, QLabel, QWidget, QHBoxLayout, QDateEdit
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QDate
import qtawesome as qta
from db_manager import get_medications_for_patient, add_medication, delete_medication, update_medication_end_date
from medication_dialog import MedicationDialog # <-- CORRECTED IMPORT

class MedicationsView(QDialog):
    def __init__(self, patient_id, patient_name, parent=None):
        super().__init__(parent)
        self.patient_id = patient_id
        
        self.setWindowTitle(f"Medications for {patient_name}")
        self.setMinimumSize(800, 500)
        
        layout = QVBoxLayout(self)
        
        add_btn = QPushButton("💊 Add New Medication")
        add_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        add_btn.setIcon(qta.icon('fa5s.plus', color='white'))
        add_btn.setStyleSheet("padding: 10px; background-color: #28a745; color: white; border-radius: 8px;")
        add_btn.clicked.connect(self.add_new_medication)
        
        self.meds_table = QTableWidget()
        self.meds_table.setColumnCount(5)
        self.meds_table.setHorizontalHeaderLabels(["Drug Name", "Dosage", "Frequency", "End Date", "Action"])
        self.meds_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.meds_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.meds_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.meds_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.meds_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)

        layout.addWidget(add_btn)
        layout.addWidget(self.meds_table)
        
        self.load_medications()

    def load_medications(self):
        self.meds_table.setRowCount(0)
        medications = get_medications_for_patient(self.patient_id)
        
        for row, med_data in enumerate(medications):
            med_id, drug, dosage, freq, end_date = med_data
            self.meds_table.insertRow(row)
            
            self.meds_table.setItem(row, 0, QTableWidgetItem(drug))
            self.meds_table.setItem(row, 1, QTableWidgetItem(dosage))
            self.meds_table.setItem(row, 2, QTableWidgetItem(freq))

            date_edit = QDateEdit(calendarPopup=True)
            date_edit.setDisplayFormat("yyyy-MM-dd")
            if end_date:
                date_edit.setDate(QDate.fromString(end_date, "yyyy-MM-dd"))
            else:
                date_edit.setSpecialValueText(" ")
                date_edit.setDate(QDate())
            
            date_edit.dateChanged.connect(lambda _, mid=med_id, de=date_edit: self.end_date_changed(mid, de.date()))

            delete_btn = QPushButton("Delete")
            delete_btn.setIcon(qta.icon('fa5s.trash-alt', color='white'))
            delete_btn.setStyleSheet("background-color: #dc3545; color: white; padding: 5px; margin: 2px;")
            delete_btn.clicked.connect(lambda _, mid=med_id: self.delete_med(mid))
            
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(0, 0, 0, 0)
            action_layout.addWidget(delete_btn)
            action_layout.setAlignment(Qt.AlignCenter)

            self.meds_table.setCellWidget(row, 3, date_edit)
            self.meds_table.setCellWidget(row, 4, action_widget)

    def add_new_medication(self):
        dialog = MedicationDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            if data:
                add_medication(self.patient_id, data["drug_name"], data["dosage"], data["frequency"], data["end_date"])
                self.load_medications()
    
    def delete_med(self, medication_id):
        reply = QMessageBox.question(self, 'Confirm Deletion', 
                                     "Are you sure you want to delete this medication record?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            delete_medication(medication_id)
            self.load_medications()

    def end_date_changed(self, medication_id, new_date):
        end_date_str = ""
        if new_date.isValid():
            end_date_str = new_date.toString("yyyy-MM-dd")
        update_medication_end_date(medication_id, end_date_str)