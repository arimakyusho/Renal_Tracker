# endorsement_dialog.py
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton, QMessageBox
from PyQt5.QtGui import QFont

class EndorsementDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New Endorsement")
        self.setFixedSize(400, 300)
        
        layout = QVBoxLayout(self)
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Enter endorsement notes here...")
        self.notes_edit.setFont(QFont("Segoe UI", 10))
        
        save_btn = QPushButton("Save Endorsement")
        save_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        save_btn.setStyleSheet("background-color: #007bff; color: white; padding: 10px; border-radius: 8px;")
        save_btn.clicked.connect(self.accept)
        
        layout.addWidget(self.notes_edit)
        layout.addWidget(save_btn)

    def get_notes(self):
        return self.notes_edit.toPlainText()