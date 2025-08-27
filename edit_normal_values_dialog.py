# edit_normal_values_dialog.py
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox, QHeaderView
from PyQt5.QtGui import QFont
from db_manager import get_normal_values, update_normal_value

class EditNormalValuesDialog(QDialog):
    def __init__(self, test_names, parent=None):
        super().__init__(parent)
        self.test_names = test_names
        self.setWindowTitle("Edit Normal Values")
        self.setMinimumSize(500, 400)
        
        layout = QVBoxLayout(self)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Test Name", "Lower Bound", "Upper Bound", "Unit"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        save_btn = QPushButton("Save All Changes")
        save_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        save_btn.clicked.connect(self.save_changes)
        
        layout.addWidget(self.table)
        layout.addWidget(save_btn)
        
        self.populate_table()

    def populate_table(self):
        normal_values = get_normal_values()
        self.table.setRowCount(len(self.test_names))
        for i, name in enumerate(self.test_names):
            # Test Name (not editable)
            name_item = QTableWidgetItem(name)
            name_item.setFlags(name_item.flags() ^ 1) # Make read-only
            self.table.setItem(i, 0, name_item)
            
            # Populate with existing values if they exist
            if name in normal_values:
                lower, upper, unit = normal_values[name]
                self.table.setItem(i, 1, QTableWidgetItem(str(lower)))
                self.table.setItem(i, 2, QTableWidgetItem(str(upper)))
                self.table.setItem(i, 3, QTableWidgetItem(unit))

    def save_changes(self):
        for i in range(self.table.rowCount()):
            test_name = self.table.item(i, 0).text()
            try:
                lower = float(self.table.item(i, 1).text()) if self.table.item(i, 1) else None
                upper = float(self.table.item(i, 2).text()) if self.table.item(i, 2) else None
                unit = self.table.item(i, 3).text() if self.table.item(i, 3) else ''
                update_normal_value(test_name, lower, upper, unit)
            except (ValueError, TypeError):
                QMessageBox.warning(self, "Input Error", f"Invalid number format for '{test_name}'. Please enter numbers only for bounds.")
                return
        
        QMessageBox.information(self, "Success", "Normal values have been updated.")
        self.accept()