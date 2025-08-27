# diagnostics_view.py
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QPushButton, QMessageBox, QListWidget, QListWidgetItem,
    QLabel, QFrame, QTabWidget, QWidget, QHBoxLayout, QStackedWidget, QFormLayout,
    QLineEdit, QTextEdit, QDateEdit
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QSize, QDate
import qtawesome as qta
from db_manager import get_diagnostic_reports, add_diagnostic_report, delete_diagnostic_report

class DiagnosticsView(QDialog):
    def __init__(self, patient_id, patient_name, current_user, parent=None):
        super().__init__(parent)
        self.patient_id = patient_id
        self.current_user = current_user
        
        self.setWindowTitle(f"Diagnostic History for {patient_name}")
        self.setMinimumSize(900, 700)
        self.setStyleSheet("QDialog { background-color: #f8f9fa; }")

        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        nav_widget = self.create_navigation()
        main_layout.addWidget(nav_widget)

        self.pages_stack = QStackedWidget()
        self.report_pages = {}
        
        report_types = ["X-ray", "Ultrasound", "2D Echo", "CT-Scan"]
        for report_type in report_types:
            page = self.create_report_page(report_type)
            self.pages_stack.addWidget(page)
            self.report_pages[report_type] = page

        main_layout.addWidget(self.pages_stack)
        
        self.nav_list.setCurrentRow(0)

    def create_navigation(self):
        nav_widget = QWidget()
        nav_widget.setFixedWidth(200)
        nav_widget.setStyleSheet("background-color: #e9ecef; border-right: 1px solid #dee2e6;")
        nav_layout = QVBoxLayout(nav_widget)
        
        nav_label = QLabel("Report Types")
        nav_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        nav_label.setAlignment(Qt.AlignCenter)
        nav_label.setStyleSheet("padding: 10px;")

        self.nav_list = QListWidget()
        # --- SET BOLD FONT FOR NAVIGATION LIST ---
        self.nav_list.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.nav_list.setStyleSheet("""
            QListWidget { border: none; outline: 0; }
            QListWidget::item { padding: 15px; }
            QListWidget::item:selected { background-color: #007bff; color: white; }
        """)
        
        self.nav_list.addItems(["X-ray", "Ultrasound", "2D Echo", "CT-Scan"])
        self.nav_list.currentItemChanged.connect(self.switch_page)
        
        nav_layout.addWidget(nav_label)
        nav_layout.addWidget(self.nav_list)
        return nav_widget

    def create_report_page(self, report_type):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        form_frame = QFrame()
        form_frame.setStyleSheet("background-color: white; border-radius: 8px; padding: 15px;")
        form_layout = QVBoxLayout(form_frame)
        
        form_title = QLabel(f"Add New {report_type} Record")
        form_title.setFont(QFont("Segoe UI", 12, QFont.Bold))

        form = QFormLayout()
        form.setSpacing(10)
        
        input_style = "QLineEdit, QTextEdit, QDateEdit { border: 1px solid #ced4da; border-radius: 6px; padding: 8px; }"
        
        date_edit = QDateEdit(calendarPopup=True, date=QDate.currentDate())
        date_edit.setStyleSheet(input_style)
        
        specific_type_edit = QLineEdit()
        specific_type_edit.setStyleSheet(input_style)
        
        findings_edit = QTextEdit()
        findings_edit.setStyleSheet(input_style)
        
        form.addRow("Date:", date_edit)
        
        if report_type in ["X-ray", "Ultrasound", "CT-Scan"]:
            form.addRow(f"Type of {report_type}:", specific_type_edit)
        
        form.addRow("Findings:", findings_edit)

        # --- ADDED STYLING TO THE SAVE BUTTON ---
        save_btn = QPushButton("Save New Record")
        save_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 10px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        save_btn.clicked.connect(lambda: self.add_new_record(report_type, date_edit, specific_type_edit, findings_edit))

        form_layout.addWidget(form_title)
        form_layout.addLayout(form)
        form_layout.addWidget(save_btn, 0, Qt.AlignRight)

        history_label = QLabel("Existing Records")
        history_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        history_label.setStyleSheet("margin-top: 15px;")
        
        report_list = QListWidget()
        
        layout.addWidget(form_frame)
        layout.addWidget(history_label)
        layout.addWidget(report_list)
        
        page.setProperty("report_list", report_list)
        page.setProperty("date_edit", date_edit)
        page.setProperty("specific_type_edit", specific_type_edit)
        page.setProperty("findings_edit", findings_edit)
        
        return page

    def switch_page(self, current, previous):
        if current:
            self.pages_stack.setCurrentIndex(self.nav_list.row(current))
            self.load_reports(current.text())

    def refresh_all_tabs(self):
        for report_type in self.report_pages.keys():
            self.load_reports(report_type)

    def load_reports(self, report_type):
        page = self.report_pages[report_type]
        report_list = page.property("report_list")
        report_list.clear()
        
        reports = get_diagnostic_reports(self.patient_id, report_type)
        if not reports:
            report_list.addItem(f"No {report_type} records found.")
            return

        for report_id, specific_type, findings, report_date, staff_name in reports:
            item_widget = QFrame()
            item_widget.setStyleSheet("border: 1px solid #e0e0e0; border-radius: 5px; background-color: #fdfdfd; margin: 5px;")
            item_layout = QVBoxLayout(item_widget)

            header_text = f"<b>Date:</b> {report_date}"
            if specific_type:
                header_text += f"&nbsp;&nbsp;&nbsp;<b>Type:</b> {specific_type}"
            header_text += f"&nbsp;&nbsp;&nbsp;<b>By:</b> {staff_name}"
            
            header = QLabel(header_text)
            body = QLabel(findings)
            body.setWordWrap(True)
            
            delete_btn = QPushButton("Delete")
            delete_btn.setFixedWidth(80)
            delete_btn.clicked.connect(lambda _, rid=report_id: self.delete_record(rid))
            
            header_layout = QHBoxLayout()
            header_layout.addWidget(header)
            header_layout.addStretch()
            header_layout.addWidget(delete_btn)

            item_layout.addLayout(header_layout)
            item_layout.addWidget(body)

            list_item = QListWidgetItem(report_list)
            list_item.setSizeHint(item_widget.sizeHint())
            report_list.addItem(list_item)
            report_list.setItemWidget(list_item, item_widget)
            
    def add_new_record(self, report_type, date_edit, specific_type_edit, findings_edit):
        findings = findings_edit.toPlainText()
        if not findings.strip():
            QMessageBox.warning(self, "Input Error", "Findings cannot be empty.")
            return
            
        add_diagnostic_report(
            self.patient_id,
            report_type,
            specific_type_edit.text() if report_type in ["X-ray", "Ultrasound", "CT-Scan"] else None,
            findings,
            date_edit.date().toString("yyyy-MM-dd"),
            self.current_user
        )
        findings_edit.clear()
        specific_type_edit.clear()
        self.load_reports(report_type)

    def delete_record(self, report_id):
        reply = QMessageBox.question(self, 'Confirm Deletion', 
                                     "Are you sure you want to permanently delete this record?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            delete_diagnostic_report(report_id)
            self.refresh_all_tabs()