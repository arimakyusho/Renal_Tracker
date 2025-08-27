# lab_values_view.py
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QPushButton, QMessageBox, QListWidget, QListWidgetItem,
    QLabel, QFrame, QGridLayout
)
from PyQt5.QtGui import QFont
from db_manager import get_lab_entries_for_patient, get_lab_results_for_entry, add_lab_entry
from add_lab_entry_dialog import AddLabEntryDialog

class LabValuesView(QDialog):
    def __init__(self, patient_id, patient_name, current_user, parent=None):
        super().__init__(parent)
        self.patient_id = patient_id
        self.current_user = current_user
        self.setWindowTitle(f"Lab Value History for {patient_name}")
        self.setMinimumSize(700, 600)
        
        self.test_sections = {
            "Hematology": ["Hemoglobin", "Hematocrit", "RBC", "WBC", "Platelet Count", "Neutrophils", "Lymphocytes", "Monocytes", "Eosinophils", "Basophil", "MCV", "MCH", "MCHC"],
            "Chemistry": ["Urea Nitrogen", "Creatinine", "Sodium", "Potassium", "Phosphorus", "Calcium", "Albumin"],
            "Hepa Screening": ["HBSAG Screening", "Anti-HBS Titer", "Anti-HCV"]
        }
        
        layout = QVBoxLayout(self)
        
        add_btn = QPushButton("➕ Add New Lab Entry")
        add_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        add_btn.setStyleSheet("padding: 10px; background-color: #28a745; color: white; border-radius: 8px;")
        add_btn.clicked.connect(self.add_new_entry)
        
        self.entries_list = QListWidget()
        
        layout.addWidget(add_btn)
        layout.addWidget(self.entries_list)
        
        self.load_entries()

    def load_entries(self):
        self.entries_list.clear()
        entries = get_lab_entries_for_patient(self.patient_id)
        
        if not entries:
            self.entries_list.addItem("No lab entries found for this patient.")
            return

        for entry_id, staff_name, timestamp in entries:
            results = get_lab_results_for_entry(entry_id)
            
            item_widget = QFrame()
            item_widget.setStyleSheet("border: 1px solid #e0e0e0; border-radius: 5px; background-color: white; margin: 5px;")
            item_layout = QVBoxLayout(item_widget)

            header = QLabel(f"<b>By:</b> {staff_name} &nbsp;&nbsp;&nbsp; <b>On:</b> {timestamp}")
            header.setFont(QFont("Segoe UI", 11, QFont.Bold))
            
            grid_layout = QGridLayout()
            row, col = 0, 0
            for test, value in results:
                label = QLabel(f"<b>{test}:</b> {value}")
                grid_layout.addWidget(label, row, col)
                col += 1
                if col == 3: # 3 columns of results
                    col = 0
                    row += 1

            item_layout.addWidget(header)
            item_layout.addLayout(grid_layout)

            list_item = QListWidgetItem(self.entries_list)
            list_item.setSizeHint(item_widget.sizeHint())
            self.entries_list.addItem(list_item)
            self.entries_list.setItemWidget(list_item, item_widget)
            
    def add_new_entry(self):
        dialog = AddLabEntryDialog(self.test_sections, self)
        if dialog.exec_() == QDialog.Accepted:
            results = dialog.get_results()
            if not results:
                QMessageBox.warning(self, "Input Error", "No values were entered.")
                return
            
            add_lab_entry(self.patient_id, self.current_user, results)
            self.load_entries()