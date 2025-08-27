# appointment_dialog.py
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QTextEdit, QPushButton, QComboBox,
                             QDateEdit, QTimeEdit, QFormLayout, QMessageBox,
                             QScrollArea, QWidget)
from PyQt5.QtCore import QDate, QTime, Qt
from db_manager import db # Import the database manager

class AppointmentDialog(QDialog):
    def __init__(self, db_manager, logged_in_user_id, appointment_data=None, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.logged_in_user_id = logged_in_user_id
        self.appointment_data = appointment_data # Data for editing an existing appointment
        self.patient_id_for_dialog = None # To pre-fill patient if coming from patient profile

        self.setWindowTitle("Add/Edit Appointment")
        self.setMinimumSize(500, 550) # Increased height for more fields

        self.init_ui()
        self.load_patients_into_combo()
        if self.appointment_data:
            self.load_appointment_data()
            self.setWindowTitle("Edit Appointment")
        else:
            self.setWindowTitle("Add New Appointment")

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        scroll_area = QScrollArea(self)
        scroll_area_content = QWidget()
        form_layout = QFormLayout(scroll_area_content)
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(scroll_area_content)

        # Patient selection
        self.patient_combo = QComboBox()
        self.patient_combo.setEditable(True) # Allow typing to search
        self.patient_combo.setInsertPolicy(QComboBox.NoInsert)
        self.patient_combo.activated.connect(self._update_patient_id) # Connect to a method to store selected patient ID
        form_layout.addRow("Patient:", self.patient_combo)
        self.selected_patient_id = None # Store the actual patient_id

        self.date_edit = QDateEdit(calendarPopup=True)
        self.date_edit.setDate(QDate.currentDate())
        form_layout.addRow("Date:", self.date_edit)

        self.time_edit = QTimeEdit()
        self.time_edit.setDisplayFormat("hh:mm AP")
        self.time_edit.setTime(QTime.currentTime().addSecs(3600)) # Default to 1 hour from now
        form_layout.addRow("Time:", self.time_edit)

        self.reason_input = QLineEdit()
        form_layout.addRow("Reason:", self.reason_input)

        self.status_combo = QComboBox()
        self.status_combo.addItems(["Scheduled", "Completed", "Cancelled", "Rescheduled"])
        form_layout.addRow("Status:", self.status_combo)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Any additional notes for the appointment...")
        form_layout.addRow("Notes:", self.notes_input)

        # Buttons
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Save")
        self.save_button.clicked.connect(self.save_appointment)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject) # Closes dialog without saving

        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)

        main_layout.addWidget(scroll_area)
        main_layout.addLayout(button_layout)

    def load_patients_into_combo(self):
        self.patient_combo.clear()
        patients = self.db_manager.get_all_patients()
        self.patient_map = {} # Map patient_name to patient_id
        if patients:
            for patient in patients:
                patient_name = patient['full_name']
                patient_id = patient['id']
                self.patient_combo.addItem(patient_name, patient_id)
                self.patient_map[patient_name] = patient_id
        
        # Manually connect textChanged to filter combo box
        self.patient_combo.lineEdit().textChanged.connect(self._filter_patient_combo)

    def _filter_patient_combo(self, text):
        # Temporarily block signals to prevent recursive calls
        self.patient_combo.blockSignals(True)
        self.patient_combo.clear()

        filtered_patients = []
        patients = self.db_manager.get_all_patients() # Re-fetch or use a cached list
        for patient in patients:
            if text.lower() in patient['full_name'].lower():
                filtered_patients.append((patient['full_name'], patient['id']))
        
        # Add filtered items
        for name, pid in filtered_patients:
            self.patient_combo.addItem(name, pid)
        
        # If no text, add all back
        if not text:
            self.load_patients_into_combo() # Re-populate all if text is cleared

        self.patient_combo.showPopup() # Keep popup open for selection
        self.patient_combo.blockSignals(False)

    def _update_patient_id(self, index):
        # This gets triggered when an item is selected from the dropdown
        if index >= 0:
            self.selected_patient_id = self.patient_combo.itemData(index)
        else:
            self.selected_patient_id = None # No patient selected

    def set_patient_id(self, patient_id):
        # Used when opening dialog from patient profile view
        self.patient_id_for_dialog = patient_id
        if self.patient_id_for_dialog:
            patient = self.db_manager.get_patient_by_id(self.patient_id_for_dialog)
            if patient:
                # Find the index of the patient in the QComboBox
                index = self.patient_combo.findData(patient['id'])
                if index != -1:
                    self.patient_combo.setCurrentIndex(index)
                    self.patient_combo.setEnabled(False) # Disable changing patient for this context
                    self.selected_patient_id = patient['id']

    def load_appointment_data(self):
        if self.appointment_data:
            self.selected_patient_id = self.appointment_data['patient_id']
            # Set patient combo
            patient_name = self.db_manager.get_patient_by_id(self.selected_patient_id)['full_name']
            index = self.patient_combo.findText(patient_name)
            if index != -1:
                self.patient_combo.setCurrentIndex(index)
            self.patient_combo.setEnabled(False) # Don't allow changing patient for existing appointments

            self.date_edit.setDate(QDate.fromString(self.appointment_data['appointment_date'], "yyyy-MM-dd"))
            self.time_edit.setTime(QTime.fromString(self.appointment_data['appointment_time'], "HH:mm"))
            self.reason_input.setText(self.appointment_data['reason'])
            self.status_combo.setCurrentText(self.appointment_data['status'])
            self.notes_input.setText(self.appointment_data['notes'])
            # Store ID for update operation
            self.appointment_id = self.appointment_data['id']

    def save_appointment(self):
        # Ensure a patient is selected, even if typing in combo box
        current_patient_text = self.patient_combo.currentText()
        if current_patient_text and current_patient_text in self.patient_map:
            patient_id = self.patient_map[current_patient_text]
        elif self.selected_patient_id: # Patient was pre-set
            patient_id = self.selected_patient_id
        else:
            QMessageBox.warning(self, "Input Error", "Please select a valid patient.")
            return

        appointment_date = self.date_edit.date().toString("yyyy-MM-dd")
        appointment_time = self.time_edit.time().toString("HH:mm")
        reason = self.reason_input.text().strip()
        status = self.status_combo.currentText()
        notes = self.notes_input.toPlainText().strip()

        if not patient_id or not appointment_date or not appointment_time or not reason:
            QMessageBox.warning(self, "Input Error", "Please fill in all required fields (Patient, Date, Time, Reason).")
            return

        if self.appointment_data: # Editing existing
            success = self.db_manager.update_appointment(
                self.appointment_id, patient_id, appointment_date, appointment_time, reason, status, notes
            )
            if success:
                self.db_manager.log_activity(self.logged_in_user_id, self.db_manager.get_user_by_id(self.logged_in_user_id)['username'],
                                            'Update Appointment', f"Updated appointment for Patient ID: {patient_id}")
                QMessageBox.information(self, "Success", "Appointment updated successfully!")
                self.accept() # Close dialog
            else:
                QMessageBox.critical(self, "Error", "Failed to update appointment.")
        else: # Adding new
            appointment_id = self.db_manager.add_appointment(
                patient_id, appointment_date, appointment_time, reason, status, notes, self.logged_in_user_id
            )
            if appointment_id:
                self.db_manager.log_activity(self.logged_in_user_id, self.db_manager.get_user_by_id(self.logged_in_user_id)['username'],
                                            'Add Appointment', f"Added new appointment for Patient ID: {patient_id}")
                QMessageBox.information(self, "Success", "Appointment added successfully!")
                self.accept() # Close dialog
            else:
                QMessageBox.critical(self, "Error", "Failed to add appointment.")

# --- End of appointment_dialog.py ---