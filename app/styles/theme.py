APP_STYLE = '''
QWidget#mainContainer {
    background-color: white;
}

QLabel#mainTitle {
    color: #e30613;
    font-size: 30px;
    font-weight: bold;
    padding: 20px;
}

QLabel#subtitle {
    color: #29235c;
    font-size: 18px;
    padding-bottom: 10px;
}

QLabel#statusLabel, QLabel#summaryLabel {
    color: #29235c;
    font-size: 13px;
    padding: 10px;
    background-color: #f1f1f1;
    border-radius: 5px;
    font-weight: bold;
}

QPushButton#menuButton, QPushButton#primaryButton,
QPushButton#saveButton {
    background-color: #29235c;
    color: white;
    border: none;
    border-radius: 6px;
    font-size: 15px;
    font-weight: bold;
    padding: 10px;
    min-height: 38px;
}

QPushButton#menuButton:hover, QPushButton#primaryButton:hover,
QPushButton#saveButton:hover {
    background-color: #e30613;
}

QPushButton#secondaryButton {
    background-color: #dddddd;
    color: #222222;
    border: none;
    border-radius: 5px;
    padding: 9px 14px;
}

QPushButton#dangerButton {
    background-color: #e7e7e7;
    color: #9b0008;
    border: none;
    border-radius: 5px;
    padding: 9px 14px;
    font-weight: bold;
}

QPushButton#dangerButton:hover {
    background-color: #e30613;
    color: white;
}

QDialog {
    background-color: white;
}

QLabel#dialogTitle {
    color: #e30613;
    font-size: 24px;
    font-weight: bold;
    padding: 8px 0 12px 0;
}

QGroupBox {
    color: #29235c;
    font-size: 15px;
    font-weight: bold;
    border: 1px solid #c8c8c8;
    border-radius: 6px;
    margin-top: 12px;
    padding: 16px 10px 10px 10px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}

QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    min-height: 30px;
    border: 1px solid #b8b8b8;
    border-radius: 4px;
    padding: 2px 7px;
    background-color: white;
    color: #222222;
}

QTableWidget {
    border: 1px solid #b8b8b8;
    gridline-color: #dddddd;
    selection-background-color: #d9d7ec;
    selection-color: #222222;
}

QHeaderView::section {
    background-color: #29235c;
    color: white;
    padding: 7px;
    border: none;
    font-weight: bold;
}
'''
