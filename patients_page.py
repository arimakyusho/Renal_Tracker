# patients_page.py
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QTableWidget, QTableWidgetItem, QHeaderView, 
    QMessageBox, QDialog, QCheckBox, QToolButton, QListWidget, QListWidgetItem,
    QApplication
)
from PyQt5.QtGui import QFont, QColor, QBrush
from PyQt5.QtCore import Qt, QSize
import qtawesome as qta
from db_manager import get_all_patients, delete_patient, search_patients, get_patient_by_id, log_activity
from patient_dialog import PatientDialog
from patient_profile_view import PatientProfileView
from endorsement_view import EndorsementView
from lab_values_view import LabValuesView
from diagnostics_view import DiagnosticsView
from medications_view import MedicationsView
from datetime import datetime

class PatientsPage(QWidget):
    def __init__(self, current_user, current_user_role):
        super().__init__()
        self.current_user = current_user
        self.current_user_role = current_user_role
        self.setup_ui()
    
    def create_right_panel(self):
        panel = QFrame()
        panel.setObjectName("sub_panel")
        panel.setFixedWidth(250)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(0, 10, 0, 10)
        panel_layout.setSpacing(5)
        sub_components_label = QLabel("Sub-Components")
        sub_components_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        sub_components_label.setStyleSheet("padding: 10px 15px; color: #007bff; background-color: transparent;")
        panel_layout.addWidget(sub_components_label)
        self.sub_components_list = QListWidget()
        sub_components_items = {
            "Patient Profile": qta.icon('fa5s.user-circle'),
            "Medications": qta.icon('fa5s.pills')
        }
        if self.current_user_role == 'staff nurse':
            sub_components_items["Endorsement"] = qta.icon('fa5s.exchange-alt')
        sub_components_items.update({ "Lab Values": qta.icon('fa5s.flask'), "Diagnostics": qta.icon('fa5s.stethoscope') })
        for text, icon in sub_components_items.items():
            item = QListWidgetItem(icon, text)
            self.sub_components_list.addItem(item)
        self.sub_components_list.setIconSize(QSize(18, 18))
        self.sub_components_list.itemClicked.connect(self.on_sub_component_clicked)
        panel_layout.addWidget(self.sub_components_list)
        return panel
        
    def on_sub_component_clicked(self, item):
        patient_id, patient_name = self.get_selected_patient_id_and_name()
        if patient_id is None:
            QMessageBox.warning(self, "Selection Error", "Please select a patient from the list first.")
            self.sub_components_list.clearSelection()
            return
        action = item.text()
        if action == "Patient Profile": self.open_patient_profile()
        elif action == "Endorsement": self.open_endorsement_view()
        elif action == "Medications": self.open_medications_view()
        elif action == "Lab Values": self.open_lab_values_view()
        elif action == "Diagnostics": self.open_diagnostics_view()

    # (The rest of the file is unchanged but cleaned of local styles)
    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        left_panel = QWidget()
        left_panel.setStyleSheet("background-color: transparent;")
        layout = QVBoxLayout(left_panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        toolbar = self.create_toolbar()
        table_container = QFrame()
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(1, 1, 1, 1)
        self.patients_table = QTableWidget()
        self.patients_table.setColumnCount(6)
        self.patients_table.setHorizontalHeaderLabels(["", "ID", "Full Name", "Age", "Gender", "Status"])
        self.patients_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.patients_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.patients_table.itemSelectionChanged.connect(self.update_button_states)
        self.patients_table.doubleClicked.connect(self.edit_selected_patient)
        self.patients_table.verticalHeader().setVisible(False)
        self.patients_table.setAlternatingRowColors(True)
        self.patients_table.horizontalHeader().setStretchLastSection(True)
        self.patients_table.setColumnWidth(0, 40)
        self.patients_table.setColumnWidth(1, 60)
        self.patients_table.setColumnWidth(3, 80)
        self.patients_table.setColumnWidth(4, 100)
        self.patients_table.setColumnWidth(5, 100)
        self.patients_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        table_layout.addWidget(self.patients_table)
        layout.addWidget(toolbar)
        layout.addWidget(table_container)
        right_panel = self.create_right_panel()
        main_layout.addWidget(left_panel, 3)
        main_layout.addWidget(right_panel, 1)
        self.populate_patients_table()
        self.update_button_states()
    def create_toolbar(self):
        toolbar = QFrame()
        toolbar.setStyleSheet("background-color: transparent;")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(0, 0, 0, 0)
        toolbar_layout.setSpacing(10)
        self.add_btn = self.create_toolbar_button("New", "fa5s.plus")
        self.add_btn.clicked.connect(self.add_new_patient)
        self.edit_btn = self.create_toolbar_button("Edit", "fa5s.edit")
        self.edit_btn.clicked.connect(self.edit_selected_patient)
        self.delete_btn = self.create_toolbar_button("Delete", "fa5s.trash-alt")
        self.delete_btn.setObjectName("delete_button")
        self.delete_btn.clicked.connect(self.delete_selected_patient)
        self.show_deceased_check = QCheckBox("Show Deceased")
        self.show_deceased_check.setFont(QFont("Segoe UI", 10))
        self.show_deceased_check.stateChanged.connect(self.populate_patients_table)
        toolbar_layout.addWidget(self.add_btn)
        toolbar_layout.addWidget(self.edit_btn)
        toolbar_layout.addWidget(self.delete_btn)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.show_deceased_check)
        return toolbar
    def create_toolbar_button(self, text, icon_name):
        button = QToolButton()
        button.setText(text)
        button.setIcon(qta.icon(icon_name, color='#333', color_active='#fff'))
        button.setIconSize(QSize(14, 14))
        button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        button.setFont(QFont("Segoe UI", 10))
        return button
    def search(self, query):
        include_deceased = self.show_deceased_check.isChecked()
        patients = search_patients(query, include_deceased)
        self.populate_patients_table(patients)
    def calculate_age(self, dob_string):
        try:
            dob = datetime.strptime(dob_string, "%Y-%m-%d").date()
            today = datetime.today().date()
            return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        except (ValueError, TypeError): return 0
    def populate_patients_table(self, patients=None):
        if patients is None or isinstance(patients, int):
            include_deceased = self.show_deceased_check.isChecked()
            patients = get_all_patients(include_deceased)
        self.patients_table.setRowCount(0)
        patient_icon = qta.icon('fa5s.user', color='#555')
        for row_num, patient_data in enumerate(patients):
            self.patients_table.insertRow(row_num)
            icon_item = QTableWidgetItem()
            icon_item.setIcon(patient_icon)
            icon_item.setTextAlignment(Qt.AlignCenter)
            self.patients_table.setItem(row_num, 0, icon_item)
            id_item = QTableWidgetItem(str(patient_data[0]))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.patients_table.setItem(row_num, 1, id_item)
            self.patients_table.setItem(row_num, 2, QTableWidgetItem(patient_data[1]))
            age = self.calculate_age(patient_data[2])
            age_item = QTableWidgetItem(str(age))
            age_item.setTextAlignment(Qt.AlignCenter)
            self.patients_table.setItem(row_num, 3, age_item)
            full_patient_data = get_patient_by_id(patient_data[0])
            gender_item = QTableWidgetItem(full_patient_data[3])
            gender_item.setTextAlignment(Qt.AlignCenter)
            self.patients_table.setItem(row_num, 4, gender_item)
            status_item = QTableWidgetItem(patient_data[4])
            status_item.setTextAlignment(Qt.AlignCenter)
            self.patients_table.setItem(row_num, 5, status_item)
            if patient_data[4] == "Deceased":
                for col in range(self.patients_table.columnCount()):
                    item = self.patients_table.item(row_num, col)
                    if item:
                        item.setForeground(QBrush(QColor("#a0a0a0")))
                        font = item.font()
                        font.setStrikeOut(True)
                        item.setFont(font)
    def update_button_states(self):
        has_selection = bool(self.patients_table.selectionModel().selectedRows())
        self.edit_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)
        self.sub_components_list.setEnabled(has_selection)
        if not has_selection: self.sub_components_list.clearSelection()
    def get_selected_patient_id_and_name(self):
        selected_rows = self.patients_table.selectionModel().selectedRows()
        if not selected_rows: return None, None
        patient_id = int(self.patients_table.item(selected_rows[0].row(), 1).text())
        patient_name = self.patients_table.item(selected_rows[0].row(), 2).text()
        return patient_id, patient_name
    def add_new_patient(self):
        dialog = PatientDialog(parent=self)
        if dialog.exec_() == QDialog.Accepted:
            log_activity(self.current_user, f"Added new patient: {dialog.full_name_input.text()}")
            self.populate_patients_table()
            self.update_button_states()
    def edit_selected_patient(self):
        patient_id, patient_name = self.get_selected_patient_id_and_name()
        if patient_id is None: return
        dialog = PatientDialog(patient_id=patient_id, parent=self)
        if dialog.exec_() == QDialog.Accepted:
            log_activity(self.current_user, f"Updated details for patient: {patient_name} (ID: {patient_id})")
            self.populate_patients_table()
            self.update_button_states()
    def delete_selected_patient(self):
        patient_id, patient_name = self.get_selected_patient_id_and_name()
        if patient_id is None: return
        reply = QMessageBox.question(self, 'Confirm Deletion', f"Are you sure you want to permanently delete patient '{patient_name}'?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            log_activity(self.current_user, f"Deleted patient: {patient_name} (ID: {patient_id})")
            delete_patient(patient_id)
            self.populate_patients_table()
            self.update_button_states()
    def open_patient_profile(self):
        patient_id, _ = self.get_selected_patient_id_and_name()
        if patient_id is None: return
        profile_view = PatientProfileView(patient_id, self)
        profile_view.exec_()
    def open_endorsement_view(self):
        patient_id, patient_name = self.get_selected_patient_id_and_name()
        if patient_id is None: return
        endorsement_view = EndorsementView(patient_id, patient_name, self.current_user, self.current_user_role, self)
        endorsement_view.exec_()
    def open_lab_values_view(self):
        patient_id, patient_name = self.get_selected_patient_id_and_name()
        if patient_id is None: return
        lab_view = LabValuesView(patient_id, patient_name, self.current_user, self)
        lab_view.exec_()
    def open_diagnostics_view(self):
        patient_id, patient_name = self.get_selected_patient_id_and_name()
        if patient_id is None: return
        diag_view = DiagnosticsView(patient_id, patient_name, self.current_user, self)
        diag_view.exec_()
    def open_medications_view(self):
        patient_id, patient_name = self.get_selected_patient_id_and_name()
        if patient_id is None: return
        med_view = MedicationsView(patient_id, patient_name, self)
        med_view.exec_()