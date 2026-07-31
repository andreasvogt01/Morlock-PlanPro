APP_STYLE = """
QWidget#appRoot,
QWidget#workspace,
QWidget#contentPage {
    background-color: #f6f7f9;
}

QFrame#sidebar {
    background-color: #29235c;
    border: none;
}

QLabel#sidebarBrand {
    color: #e30613;
    font-size: 25px;
    font-weight: bold;
}

QLabel#sidebarBrandSub {
    color: white;
    font-size: 16px;
    font-weight: bold;
    letter-spacing: 2px;
}

QLabel#sidebarProjectStatus {
    color: white;
    background-color: rgba(255, 255, 255, 0.10);
    border-radius: 6px;
    padding: 10px;
    font-size: 12px;
}

QPushButton#navButton {
    color: white;
    background-color: transparent;
    border: none;
    border-radius: 5px;
    text-align: left;
    padding: 10px 12px;
    font-size: 14px;
}

QPushButton#navButton:hover {
    background-color: rgba(255, 255, 255, 0.12);
}

QPushButton#navButton:checked {
    background-color: #e30613;
    font-weight: bold;
}

QPushButton#sidebarPrimaryButton {
    background-color: #e30613;
    color: white;
    border: none;
    border-radius: 5px;
    padding: 11px;
    font-weight: bold;
}

QPushButton#sidebarPrimaryButton:hover {
    background-color: #b8000a;
}

QPushButton#sidebarSecondaryButton {
    background-color: white;
    color: #29235c;
    border: none;
    border-radius: 5px;
    padding: 10px;
    font-weight: bold;
}

QFrame#topbar {
    background-color: white;
    border-bottom: 1px solid #dedede;
}

QLabel#topbarTitle {
    color: #29235c;
    font-size: 22px;
    font-weight: bold;
}

QLabel#topbarProject {
    color: #555555;
    font-size: 13px;
}

QLabel#pageTitle {
    color: #29235c;
    font-size: 26px;
    font-weight: bold;
}

QLabel#pageSubtitle {
    color: #606060;
    font-size: 14px;
}

QFrame#dashboardCard {
    background-color: white;
    border: 1px solid #dedede;
    border-radius: 8px;
    min-height: 130px;
}

QLabel#cardHeading {
    color: #29235c;
    font-size: 14px;
    font-weight: bold;
}

QLabel#cardValue {
    color: #222222;
    font-size: 20px;
    font-weight: bold;
    padding-top: 10px;
}

QLabel#placeholderNotice {
    background-color: white;
    border: 1px solid #dedede;
    border-radius: 8px;
    padding: 18px;
    color: #555555;
    font-size: 14px;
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

QLineEdit,
QSpinBox,
QDoubleSpinBox,
QComboBox {
    min-height: 30px;
    border: 1px solid #b8b8b8;
    border-radius: 4px;
    padding: 2px 7px;
    background-color: white;
    color: #222222;
}

QPushButton#primaryButton,
QPushButton#saveButton {
    min-height: 36px;
    background-color: #29235c;
    color: white;
    border: none;
    border-radius: 5px;
    font-weight: bold;
    padding: 5px 14px;
}

QPushButton#primaryButton:hover,
QPushButton#saveButton:hover {
    background-color: #e30613;
}

QPushButton#secondaryButton {
    min-height: 36px;
    background-color: #dddddd;
    color: #222222;
    border: none;
    border-radius: 5px;
    padding: 5px 14px;
}

QPushButton#dangerButton {
    min-height: 36px;
    background-color: #d9d9d9;
    color: #9b0008;
    border: none;
    border-radius: 5px;
    font-weight: bold;
    padding: 5px 14px;
}

QPushButton#dangerButton:hover {
    background-color: #e30613;
    color: white;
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

QLabel#summaryLabel {
    color: #29235c;
    background-color: #f1f1f1;
    padding: 10px;
    border-radius: 5px;
    font-weight: bold;
}
"""