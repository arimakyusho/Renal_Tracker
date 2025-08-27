# endorsement_view.py
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QPushButton, QMessageBox, QListWidget, QListWidgetItem, QLabel, QFrame, QHBoxLayout
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from db_manager import get_endorsements_for_patient, add_endorsement
from endorsement_dialog import EndorsementDialog

class EndorsementView(QDialog):
    def __init__(self, patient_id, patient_name, current_user, current_user_role, parent=None):
        super().__init__(parent)
        self.patient_id = patient_id
        self.patient_name = patient_name
        self.current_user = current_user
        self.current_user_role = current_user_role
        
        self.setWindowTitle(f"Endorsements for {self.patient_name}")
        self.setMinimumSize(600, 500)
        
        layout = QVBoxLayout(self)
        
        # Only show the "Add" button if the user is a Staff Nurse
        if self.current_user_role == 'staff nurse':
            add_btn = QPushButton("➕ Add New Endorsement")
            add_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
            add_btn.setStyleSheet("padding: 10px; background-color: #28a745; color: white; border-radius: 8px;")
            add_btn.clicked.connect(self.add_new_endorsement)
            layout.addWidget(add_btn)
        
        self.endorsements_list = QListWidget()
        
        layout.addWidget(self.endorsements_list)
        
        self.load_endorsements()

    def load_endorsements(self):
        self.endorsements_list.clear()
        endorsements = get_endorsements_for_patient(self.patient_id)
        if not endorsements:
            self.endorsements_list.addItem("No endorsements found for this patient.")
            return

        for staff, notes, timestamp in endorsements:
            item_widget = QFrame()
            item_widget.setStyleSheet("border: 1px solid #e0e0e0; border-radius: 5px; background-color: white;")
            item_layout = QVBoxLayout(item_widget)

            header = QLabel(f"<b>By:</b> {staff} &nbsp;&nbsp;&nbsp; <b>On:</b> {timestamp}")
            header.setFont(QFont("Segoe UI", 9, QFont.Bold))
            
            body = QLabel(notes)
            body.setFont(QFont("Segoe UI", 10))
            body.setWordWrap(True)

            item_layout.addWidget(header)
            item_layout.addWidget(body)

            list_item = QListWidgetItem(self.endorsements_list)
            list_item.setSizeHint(item_widget.sizeHint())
            self.endorsements_list.addItem(list_item)
            self.endorsements_list.setItemWidget(list_item, item_widget)
            
    def add_new_endorsement(self):
        dialog = EndorsementDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            notes = dialog.get_notes()
            if not notes.strip():
                QMessageBox.warning(self, "Input Error", "Endorsement notes cannot be empty.")
                return
            
            add_endorsement(self.patient_id, self.current_user, notes)
            self.load_endorsements()