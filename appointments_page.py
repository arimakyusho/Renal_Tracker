# appointments_page.py
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy,
                             QStackedWidget, QLineEdit, QComboBox, QDateEdit, QTimeEdit,
                             QFormLayout, QScrollArea, QGridLayout, QFrame, QMessageBox)
from PyQt5.QtCore import Qt, QDate, QTime, pyqtSignal
from PyQt5.QtGui import QFont, QPalette, QColor
import qtawesome as qta
from db_manager import db # Import the database manager
from appointment_dialog import AppointmentDialog # Import the dialog we just created
import datetime

# --- Helper Widget for a single appointment entry within a shift box ---
class ShiftAppointmentEntry(QWidget):
    # Signals to emit when data changes or an action is taken
    # Emitted when an appointment needs to be saved (new or updated)
    saveRequested = pyqtSignal(int, str, str, str, str, str, str) # patient_id, date, time, reason, status, notes, appointment_id (or None for new)
    deleteRequested = pyqtSignal(int) # appointment_id

    def __init__(self, db_manager, logged_in_user_id, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.logged_in_user_id = logged_in_user_id
        self.appointment_id = None # Stores the DB ID if this entry represents an existing appointment
        self.original_appointment_data = {} # To detect changes for update

        self.init_ui()
        self.load_patients_into_combo()
        self.clear_fields() # Start with empty fields

    def init_ui(self):
        self.setLayout(QHBoxLayout())
        self.layout().setContentsMargins(2, 2, 2, 2)
        self.layout().setSpacing(5)

        self.patient_combo = QComboBox()
        self.patient_combo.setEditable(True)
        self.patient_combo.setInsertPolicy(QComboBox.NoInsert)
        self.patient_combo.setPlaceholderText("Select Patient")
        self.patient_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.time_edit = QTimeEdit()
        self.time_edit.setDisplayFormat("hh:mm")
        self.time_edit.setTime(QTime(0, 0)) # Default to 00:00 or a sensible default
        self.time_edit.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.time_edit.setFixedWidth(70) # Adjust width if needed

        self.reason_input = QLineEdit()
        self.reason_input.setPlaceholderText("Reason")
        self.reason_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.save_button = QPushButton()
        self.save_button.setIcon(qta.icon('fa5s.save'))
        self.save_button.setFixedSize(24, 24)
        self.save_button.setToolTip("Save Appointment")
        self.save_button.clicked.connect(self._emit_save_request)

        self.delete_button = QPushButton()
        self.delete_button.setIcon(qta.icon('fa5s.trash'))
        self.delete_button.setFixedSize(24, 24)
        self.delete_button.setToolTip("Delete Appointment")
        self.delete_button.clicked.connect(self._emit_delete_request)
        self.delete_button.setVisible(False) # Hide until an appointment is loaded

        self.layout().addWidget(self.patient_combo)
        self.layout().addWidget(self.time_edit)
        self.layout().addWidget(self.reason_input)
        self.layout().addWidget(self.save_button)
        self.layout().addWidget(self.delete_button)

        # Connect textChanged to filter combo box
        self.patient_combo.lineEdit().textChanged.connect(self._filter_patient_combo)
        # Connect activated to store selected patient ID for saving later
        self.patient_combo.activated.connect(self._update_selected_patient_id)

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
        
        # Ensure that selected_patient_id is updated when text is cleared or no match is found
        # This will be handled by _update_selected_patient_id, ensure it's called on clear too

    def _filter_patient_combo(self, text):
        self.patient_combo.blockSignals(True)
        self.patient_combo.clear()

        filtered_patients = []
        all_patients = self.db_manager.get_all_patients() # Consider caching this for performance
        
        for patient in all_patients:
            if text.lower() in patient['full_name'].lower():
                filtered_patients.append((patient['full_name'], patient['id']))
        
        for name, pid in filtered_patients:
            self.patient_combo.addItem(name, pid)
        
        if not text:
            self.load_patients_into_combo() # Re-populate all if text is cleared
            
        self.patient_combo.showPopup() # Keep popup open for selection
        self.patient_combo.blockSignals(False)

    def _update_selected_patient_id(self, index):
        # This gets triggered when an item is selected from the dropdown
        if index >= 0:
            self.selected_patient_id = self.patient_combo.itemData(index)
        else:
            self.selected_patient_id = None # No patient selected

    def set_appointment_data(self, appointment_data):
        self.appointment_id = appointment_data['id']
        self.original_appointment_data = appointment_data.copy() # Store for change detection
        
        # Set patient combo
        patient_name = appointment_data['patient_name']
        index = self.patient_combo.findText(patient_name)
        if index != -1:
            self.patient_combo.setCurrentIndex(index)
            self.selected_patient_id = self.patient_combo.itemData(index)
        else:
            # Fallback if patient name not found in current list (e.g., deleted patient)
            self.patient_combo.setEditText(patient_name)
            self.selected_patient_id = appointment_data['patient_id'] # Use ID directly
            
        self.time_edit.setTime(QTime.fromString(appointment_data['appointment_time'], "HH:mm"))
        self.reason_input.setText(appointment_data['reason'])
        self.delete_button.setVisible(True) # Show delete button for existing appointment

    def get_current_input_data(self):
        # Attempt to get selected patient_id
        current_patient_text = self.patient_combo.currentText()
        patient_id = self.selected_patient_id # Start with the ID from combo selection

        # If user typed something not selected from dropdown, try to find it
        if not patient_id and current_patient_text:
            if current_patient_text in self.patient_map:
                patient_id = self.patient_map[current_patient_text]
            else:
                # If typed text doesn't match an existing patient, return None for patient_id
                # Or you might want to show a warning/error here
                pass # Will be handled by validation in save_appointment

        return {
            'patient_id': patient_id,
            'appointment_time': self.time_edit.time().toString("HH:mm"),
            'reason': self.reason_input.text().strip(),
            # Status and notes will be hardcoded/defaulted for this simplified inline entry
            'status': 'Scheduled', # Default for inline entries
            'notes': '' # Default empty for inline entries
        }

    def _emit_save_request(self):
        data = self.get_current_input_data()
        
        if not data['patient_id'] or not data['reason'] or data['appointment_time'] == "00:00":
            QMessageBox.warning(self, "Input Error", "Please select a patient, time, and reason.")
            return

        # Check if data has changed for existing appointment
        if self.appointment_id:
            # Compare current data with original_appointment_data
            # We need to map original_appointment_data keys to get_current_input_data keys
            changed = False
            if self.original_appointment_data['patient_id'] != data['patient_id']: changed = True
            if self.original_appointment_data['appointment_time'] != data['appointment_time']: changed = True
            if self.original_appointment_data['reason'] != data['reason']: changed = True

            if not changed:
                QMessageBox.information(self, "No Changes", "No changes detected to save.")
                return

        self.saveRequested.emit(
            data['patient_id'],
            "", # Date will be set by parent widget
            data['appointment_time'],
            data['reason'],
            data['status'],
            data['notes'],
            self.appointment_id # Will be None for new, ID for existing
        )

    def _emit_delete_request(self):
        if self.appointment_id:
            reply = QMessageBox.question(self, 'Confirm Delete',
                                         f"Are you sure you want to delete this appointment for {self.patient_combo.currentText()}?",
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.deleteRequested.emit(self.appointment_id)

    def clear_fields(self):
        self.appointment_id = None
        self.original_appointment_data = {}
        self.patient_combo.clearEditText()
        self.patient_combo.setCurrentIndex(-1)
        self.selected_patient_id = None
        self.time_edit.setTime(QTime(0, 0))
        self.reason_input.clear()
        self.delete_button.setVisible(False) # Hide delete button for empty/new entry

# --- Main Appointments Page ---
class AppointmentsPage(QWidget):
    def __init__(self, db_manager, logged_in_user_id, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.logged_in_user_id = logged_in_user_id

        # Define shifts with start/end times relative to the "day" the shift starts on
        # For Shift 5 (12 AM - 4 AM), it visually starts on the previous day's schedule
        # but the time falls on the current day's start. This logic will need careful handling.
        self.shifts = {
            "Shift 1 (4AM-8AM)": (datetime.time(4, 0), datetime.time(8, 0)),
            "Shift 2 (9AM-1PM)": (datetime.time(9, 0), datetime.time(13, 0)),
            "Shift 3 (2PM-6PM)": (datetime.time(14, 0), datetime.time(18, 0)),
            "Shift 4 (7PM-11PM)": (datetime.time(19, 0), datetime.time(23, 0)),
            "Shift 5 (12AM-4AM)": (datetime.time(0, 0), datetime.time(4, 0)) # Spans days, special handling needed
        }
        self.shift_names_ordered = list(self.shifts.keys()) # Maintain order for display

        self.init_ui()
        self.load_weekly_appointments()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0) # No margins
        main_layout.setSpacing(5)

        # Top Section: Title and Navigation
        top_layout = QHBoxLayout()
        top_layout.setContentsMargins(10, 10, 10, 10)
        
        self.title_label = QLabel("Weekly Appointments Schedule")
        self.title_label.setFont(QFont("Arial", 18, QFont.Bold))
        self.title_label.setAlignment(Qt.AlignCenter)

        self.prev_week_button = QPushButton("Previous Week")
        self.prev_week_button.setIcon(qta.icon('fa5s.arrow-left'))
        self.prev_week_button.clicked.connect(self.go_prev_week)

        self.next_week_button = QPushButton("Next Week")
        self.next_week_button.setIcon(qta.icon('fa5s.arrow-right'))
        self.next_week_button.clicked.connect(self.go_next_week)

        top_layout.addWidget(self.prev_week_button)
        top_layout.addStretch()
        top_layout.addWidget(self.title_label)
        top_layout.addStretch()
        top_layout.addWidget(self.next_week_button)
        
        main_layout.addLayout(top_layout)

        # Weekly Date Range Label
        self.week_range_label = QLabel("Loading...")
        self.week_range_label.setFont(QFont("Arial", 12))
        self.week_range_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.week_range_label)

        # Calendar Grid (Days & Shifts)
        self.calendar_grid_layout = QGridLayout()
        self.calendar_grid_layout.setSpacing(5)
        self.calendar_grid_layout.setContentsMargins(10, 10, 10, 10)

        # Add Day Headers (Monday - Sunday)
        self.day_labels = []
        days_of_week = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        for col, day_name in enumerate(days_of_week):
            day_label = QLabel(day_name)
            day_label.setFont(QFont("Arial", 10, QFont.Bold))
            day_label.setAlignment(Qt.AlignCenter)
            day_label.setStyleSheet("background-color: #f0f0f0; padding: 5px; border: 1px solid #ddd;")
            self.calendar_grid_layout.addWidget(day_label, 0, col + 1) # Row 0, Column 1-7
            self.day_labels.append(day_label)

        # Add Shift Headers
        self.shift_labels = []
        for row, shift_name in enumerate(self.shift_names_ordered):
            shift_label = QLabel(shift_name)
            shift_label.setFont(QFont("Arial", 9, QFont.Bold))
            shift_label.setAlignment(Qt.AlignCenter)
            shift_label.setStyleSheet("background-color: #f0f0f0; padding: 5px; border: 1px solid #ddd;")
            self.calendar_grid_layout.addWidget(shift_label, row + 1, 0) # Column 0, Row 1-5
            self.shift_labels.append(shift_label)

        # Create 5 ShiftAppointmentEntry widgets within each shift box
        # Store references in a dictionary: self.shift_entries[day_index][shift_index][entry_index]
        self.shift_entries = {} # day_index (0-6 for Mon-Sun) -> shift_name -> list of ShiftAppointmentEntry
        for day_idx in range(7):
            self.shift_entries[day_idx] = {}
            for shift_name_idx, shift_name in enumerate(self.shift_names_ordered):
                shift_box_widget = QFrame()
                shift_box_widget.setFrameShape(QFrame.Box)
                shift_box_widget.setFrameShadow(QFrame.Sunken)
                shift_box_layout = QVBoxLayout(shift_box_widget)
                shift_box_layout.setContentsMargins(5, 5, 5, 5)
                shift_box_layout.setSpacing(5)
                
                self.shift_entries[day_idx][shift_name] = []
                for entry_idx in range(5): # 5 entry forms per shift
                    entry_widget = ShiftAppointmentEntry(self.db_manager, self.logged_in_user_id)
                    entry_widget.saveRequested.connect(self.handle_save_request)
                    entry_widget.deleteRequested.connect(self.handle_delete_request)
                    self.shift_entries[day_idx][shift_name].append(entry_widget)
                    shift_box_layout.addWidget(entry_widget)
                
                # Add stretch to push entries to top if fewer than 5 are used
                shift_box_layout.addStretch(1)

                self.calendar_grid_layout.addWidget(shift_box_widget, shift_name_idx + 1, day_idx + 1)
        
        main_layout.addLayout(self.calendar_grid_layout)
        main_layout.addStretch(1) # Push content to top

        # Set initial current week to the current week
        self.current_week_start = QDate.currentDate().addDays(-(QDate.currentDate().dayOfWeek() - 1)) # Monday of current week
        self.load_weekly_appointments()

    def get_week_dates(self):
        """Returns a list of QDate objects for the current week (Monday-Sunday)."""
        dates = []
        for i in range(7):
            dates.append(self.current_week_start.addDays(i))
        return dates

    def update_week_display(self):
        """Updates the week range label and day labels."""
        week_dates = self.get_week_dates()
        start_date_str = week_dates[0].toString("MMM d, yyyy")
        end_date_str = week_dates[6].toString("MMM d, yyyy")
        self.week_range_label.setText(f"{start_date_str} - {end_date_str}")

        for col, date in enumerate(week_dates):
            # Update the day label to include the date
            day_name = date.toString("ddd")
            self.day_labels[col].setText(f"{day_name}\n{date.toString('MMM d')}")
            # Highlight current day
            if date == QDate.currentDate():
                self.day_labels[col].setStyleSheet("background-color: #aaddff; padding: 5px; border: 1px solid #ddd;")
            else:
                self.day_labels[col].setStyleSheet("background-color: #f0f0f0; padding: 5px; border: 1px solid #ddd;")

    def load_weekly_appointments(self):
        """Loads appointments for the current week into the schedule grid."""
        self.update_week_display()
        week_dates = self.get_week_dates()

        # Clear all existing entries before loading new ones
        for day_idx in range(7):
            for shift_name in self.shift_names_ordered:
                for entry_widget in self.shift_entries[day_idx][shift_name]:
                    entry_widget.clear_fields()

        all_appointments = self.db_manager.get_all_appointments()
        if not all_appointments:
            return

        for appt in all_appointments:
            appt_date_str = appt['appointment_date']
            appt_time_str = appt['appointment_time']
            appt_date = QDate.fromString(appt_date_str, "yyyy-MM-dd")
            appt_time = QTime.fromString(appt_time_str, "HH:mm")

            # Find the correct day column
            day_idx = -1
            try:
                day_idx = week_dates.index(appt_date)
            except ValueError:
                # Appointment is not in the current week
                continue

            # Find the correct shift row
            shift_found = False
            for shift_name_idx, shift_name in enumerate(self.shift_names_ordered):
                shift_start_time, shift_end_time = self.shifts[shift_name]

                # Special handling for Shift 5 (12 AM - 4 AM) which crosses midnight
                if shift_name == "Shift 5 (12AM-4AM)":
                    # An appointment at 12 AM - 3:59 AM on Monday (e.g.)
                    # should appear in Shift 5 of Monday's column.
                    # The logic here is that the appointment date itself determines the column.
                    if appt_time >= shift_start_time and appt_time < shift_end_time:
                        self._add_appointment_to_slot(day_idx, shift_name, appt)
                        shift_found = True
                        break
                else: # All other shifts are within the same day
                    if appt_time >= shift_start_time and appt_time < shift_end_time:
                        self._add_appointment_to_slot(day_idx, shift_name, appt)
                        shift_found = True
                        break
            # If an appointment somehow falls outside defined shifts, it won't be displayed.

    def _add_appointment_to_slot(self, day_idx, shift_name, appt_data):
        """Adds an appointment to the first available ShiftAppointmentEntry slot."""
        for entry_widget in self.shift_entries[day_idx][shift_name]:
            if entry_widget.appointment_id is None: # Find an empty slot
                entry_widget.set_appointment_data(appt_data)
                return True
        # If no empty slot, might need to handle this (e.g., overflow indicator or show dialog)
        print(f"Warning: No empty slot found for appointment {appt_data['id']} in {shift_name} on day {day_idx}")
        return False

    def go_prev_week(self):
        self.current_week_start = self.current_week_start.addDays(-7)
        self.load_weekly_appointments()

    def go_next_week(self):
        self.current_week_start = self.current_week_start.addDays(7)
        self.load_weekly_appointments()

    def handle_save_request(self, patient_id, appointment_date_placeholder, appointment_time, reason, status, notes, appointment_id):
        """Handles save requests from ShiftAppointmentEntry widgets."""
        # The date needs to be derived from the column of the widget that emitted the signal
        # This requires knowing which day_idx the emitting widget belongs to.
        # This is complex when signals come from nested widgets.
        # A simpler approach: the save button for an inline entry implies TODAY's date, or the specific date of the cell it's in.
        # For simplicity, we'll use the *current view's* date for the day the widget is in.
        
        # Determine the date based on the parent's position in the grid layout
        sender_widget = self.sender()
        # Find the row and column of the sender_widget's parent in the grid layout
        row, col, _, _ = self.calendar_grid_layout.getItemPosition(self.calendar_grid_layout.indexOf(sender_widget.parentWidget()))
        
        day_idx = col - 1 # Column 0 is for shift labels, so actual days start at col 1
        appt_date = self.get_week_dates()[day_idx].toString("yyyy-MM-dd")

        if appointment_id: # Update
            success = self.db_manager.update_appointment(
                appointment_id, patient_id, appt_date, appointment_time, reason, status, notes
            )
            action_desc = f"Updated inline appointment {appointment_id} for Patient ID: {patient_id}"
        else: # Add new
            appointment_id_new = self.db_manager.add_appointment(
                patient_id, appt_date, appointment_time, reason, status, notes, self.logged_in_user_id
            )
            success = appointment_id_new is not None
            action_desc = f"Added new inline appointment for Patient ID: {patient_id} on {appt_date} {appointment_time}"
            if success:
                # After successful add, refresh the UI for the specific entry
                # Need to retrieve the newly added appointment data to set it to the widget
                # This is tricky because add_appointment returns lastrowid, not full row
                # Simplest for now: reload all appointments for the week.
                pass # Reload will handle updating the widget's internal ID

        if success:
            self.db_manager.log_activity(self.logged_in_user_id, self.db_manager.get_user_by_id(self.logged_in_user_id)['username'], 'Appointments', action_desc)
            QMessageBox.information(self, "Success", "Appointment saved successfully!")
            self.load_weekly_appointments() # Reload to reflect changes and update IDs
        else:
            QMessageBox.critical(self, "Error", "Failed to save appointment.")

    def handle_delete_request(self, appointment_id):
        """Handles delete requests from ShiftAppointmentEntry widgets."""
        success = self.db_manager.delete_appointment(appointment_id)
        if success:
            self.db_manager.log_activity(self.logged_in_user_id, self.db_manager.get_user_by_id(self.logged_in_user_id)['username'], 'Appointments', f"Deleted appointment ID: {appointment_id}")
            QMessageBox.information(self, "Success", "Appointment deleted successfully.")
            self.load_weekly_appointments() # Reload to refresh the view
        else:
            QMessageBox.critical(self, "Error", "Failed to delete appointment.")

# --- End of appointments_page.py ---