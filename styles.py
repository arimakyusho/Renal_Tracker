# styles.py
LIGHT_STYLE = """
    QWidget {
        background-color: #f0f2f5;
        color: #1b1b1b;
        font-family: "Segoe UI";
        font-size: 10pt;
    }
    QFrame#sidebar, QFrame#sub_panel {
        background-color: #ffffff;
    }
    QDialog, QFrame, QGroupBox {
        background-color: #ffffff;
        border-radius: 8px;
    }
    QLabel#title_label { color: #2c3e50; }
    QLabel#subtitle_label { color: #6c757d; }
    QPushButton {
        background-color: #007bff;
        color: white;
        border: none;
        padding: 10px;
        border-radius: 8px;
        font-weight: bold;
    }
    QPushButton:hover { background-color: #0056b3; }
    QPushButton:disabled { background-color: #E0E0E0; color: #999; }
    QPushButton#delete_button { background-color: #dc3545; }
    QPushButton#delete_button:hover { background-color: #c82333; }
    QPushButton#secondary_button { background-color: #6c757d; }
    QPushButton#secondary_button:hover { background-color: #5a6268; }
    QPushButton.sidebar_button { text-align: left; padding-left: 15px; background-color: transparent; color: #34495e; }
    QPushButton.sidebar_button:hover { background-color: #f0f2f5; }
    QPushButton.sidebar_button:checked { background-color: #e8f0fe; color: #1967d2; }
    QLineEdit, QTextEdit, QComboBox, QDateEdit {
        background-color: #ffffff;
        color: #1b1b1b;
        border: 1px solid #ced4da;
        border-radius: 6px;
        padding: 8px;
    }
    QLineEdit:focus, QTextEdit:focus, QComboBox:focus { border: 1px solid #007bff; }
    QTableWidget { background-color: #ffffff; border: 1px solid #E0E0E0; gridline-color: #E0E0E0; }
    QHeaderView::section { background-color: #F8F9FA; color: #333; padding: 8px; border: 1px solid #E0E0E0; font-weight: bold; }
    QTableWidget::item:selected { background-color: #E8F0FE; color: #1b1b1b; }
    QListWidget { background-color: transparent; border: none; }
    QListWidget::item:selected { background-color: #E8F0FE; color: #1b1b1b; border-left: 3px solid #1967d2; }
    QToolButton { border: 1px solid #D0D0D0; padding: 6px 12px; border-radius: 6px; background-color: white; }
    QToolButton:hover { background-color: #f8f8f8; }
"""
DARK_STYLE = """
    QWidget, QDialog {
        background-color: #2b2b2b;
        color: #f0f0f0;
        font-family: "Segoe UI";
        font-size: 10pt;
    }
    QFrame, QGroupBox {
        background-color: #3c3c3c;
        border-radius: 8px;
    }
    QFrame#sidebar { background-color: #3c3c3c; border-right: 1px solid #4a4a4a; }
    QFrame#sub_panel { background-color: #313131; border-left: 1px solid #4a4a4a; }
    QLabel#title_label { color: #f0f0f0; }
    QLabel#subtitle_label { color: #9e9e9e; }
    QPushButton {
        background-color: #0d6efd;
        color: white;
        border: none;
        padding: 10px;
        border-radius: 8px;
        font-weight: bold;
    }
    QPushButton:hover { background-color: #0b5ed7; }
    QPushButton:disabled { background-color: #555; color: #999; }
    QPushButton#delete_button { background-color: #dc3545; }
    QPushButton#delete_button:hover { background-color: #c82333; }
    QPushButton#secondary_button { background-color: #6c757d; }
    QPushButton#secondary_button:hover { background-color: #5a6268; }
    QPushButton.sidebar_button { text-align: left; padding-left: 15px; background-color: transparent; color: #f0f0f0; }
    QPushButton.sidebar_button:hover { background-color: #4a4a4a; }
    QPushButton.sidebar_button:checked { background-color: #0d6efd; color: #ffffff; }
    QLineEdit, QTextEdit, QComboBox, QDateEdit {
        background-color: #2b2b2b;
        color: #f0f0f0;
        border: 1px solid #555;
        border-radius: 6px;
        padding: 8px;
    }
    QLineEdit:focus, QTextEdit:focus, QComboBox:focus { border: 1px solid #0d6efd; }
    QTableWidget { background-color: #3c3c3c; border: 1px solid #555; gridline-color: #555; }
    QHeaderView::section { background-color: #4a4a4a; color: #f0f0f0; padding: 8px; border: 1px solid #555; font-weight: bold; }
    QTableWidget::item:selected { background-color: #0d6efd; color: white; }
    QListWidget { background-color: transparent; border: none; }
    QListWidget::item:selected { background-color: #0d6efd; color: white; border-left: 3px solid #0d6efd; }
    QToolButton { border: 1px solid #555; padding: 6px 12px; border-radius: 6px; background-color: #4a4a4a; }
    QToolButton:hover { background-color: #5a5a5a; }
"""