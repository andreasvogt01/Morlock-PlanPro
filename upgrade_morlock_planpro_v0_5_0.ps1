param(
    [string]$ProjectRoot = (Get-Location).Path
)

$ErrorActionPreference = "Stop"

Write-Host "Morlock PlanPro - UI Upgrade v0.5.0" -ForegroundColor Cyan
Write-Host "Projektordner: $ProjectRoot"

function Write-Utf8File {
    param(
        [string]$Path,
        [string]$Content
    )
    $Directory = Split-Path -Parent $Path
    if ($Directory -and -not (Test-Path $Directory)) {
        New-Item -ItemType Directory -Path $Directory -Force | Out-Null
    }
    [System.IO.File]::WriteAllText(
        $Path,
        $Content,
        [System.Text.UTF8Encoding]::new($false)
    )
}

$folders = @(
    "app\ui\pages"
)

foreach ($folder in $folders) {
    New-Item -ItemType Directory -Path (Join-Path $ProjectRoot $folder) -Force | Out-Null
}

Write-Utf8File -Path (Join-Path $ProjectRoot "app\ui\pages\__init__.py") -Content ""

$dashboardPage = @'
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class DashboardPage(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.setObjectName("contentPage")

        title = QLabel("Dashboard")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Projektübersicht und Schnellzugriff auf die wichtigsten Funktionen"
        )
        subtitle.setObjectName("pageSubtitle")

        cards = QGridLayout()
        cards.setSpacing(16)

        card_data = [
            ("Aktuelles Projekt", "Kein Projekt geöffnet"),
            ("Räume", "0 Räume erfasst"),
            ("Heizlast", "Noch keine Berechnung"),
            ("Kundenmappe", "Noch nicht erstellt"),
        ]

        self.card_value_labels: dict[str, QLabel] = {}

        for index, (heading, value) in enumerate(card_data):
            card = QFrame()
            card.setObjectName("dashboardCard")

            card_layout = QVBoxLayout(card)

            heading_label = QLabel(heading)
            heading_label.setObjectName("cardHeading")

            value_label = QLabel(value)
            value_label.setObjectName("cardValue")
            value_label.setWordWrap(True)

            card_layout.addWidget(heading_label)
            card_layout.addWidget(value_label)
            card_layout.addStretch()

            cards.addWidget(card, index // 2, index % 2)
            self.card_value_labels[heading] = value_label

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(10)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(12)
        layout.addLayout(cards)
        layout.addStretch()

    def update_project_summary(
        self,
        project_text: str,
        room_count: int = 0,
        heating_load_kw: float = 0.0,
    ) -> None:
        self.card_value_labels["Aktuelles Projekt"].setText(project_text)
        self.card_value_labels["Räume"].setText(
            f"{room_count} Räume erfasst"
        )
        if heating_load_kw > 0:
            self.card_value_labels["Heizlast"].setText(
                f"{heating_load_kw:.2f} kW"
            )
        else:
            self.card_value_labels["Heizlast"].setText(
                "Noch keine Berechnung"
            )
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "app\ui\pages\dashboard_page.py") -Content $dashboardPage

$placeholderPage = @'
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class PlaceholderPage(QWidget):
    def __init__(
        self,
        title_text: str,
        description_text: str,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("contentPage")

        title = QLabel(title_text)
        title.setObjectName("pageTitle")

        description = QLabel(description_text)
        description.setObjectName("pageSubtitle")
        description.setWordWrap(True)

        notice = QLabel(
            "Dieses Modul wird in einem der nächsten Entwicklungsschritte ergänzt."
        )
        notice.setObjectName("placeholderNotice")
        notice.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(12)
        layout.addWidget(title)
        layout.addWidget(description)
        layout.addSpacing(20)
        layout.addWidget(notice)
        layout.addStretch()
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "app\ui\pages\placeholder_page.py") -Content $placeholderPage

$mainWindow = @'
import os
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.dialogs.project_dialog import ProjectDialog
from app.dialogs.project_selection_dialog import ProjectSelectionDialog
from app.dialogs.room_dialog import RoomManagementDialog
from app.dialogs.settings_dialog import SettingsDialog
from app.pdf.report_generator import ReportGenerator
from app.services.project_service import ProjectService
from app.services.room_service import RoomService
from app.styles.theme import APP_STYLE
from app.ui.pages.dashboard_page import DashboardPage
from app.ui.pages.placeholder_page import PlaceholderPage


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.current_project_id: int | None = None
        self.current_project: dict | None = None

        self.setWindowTitle("Morlock PlanPro v0.5.0")
        self.resize(1280, 780)
        self.setMinimumSize(1050, 680)

        self._create_interface()
        self.setStyleSheet(APP_STYLE)
        self._show_page("Dashboard")

    def _create_interface(self) -> None:
        root = QWidget()
        root.setObjectName("appRoot")

        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = self._create_sidebar()
        workspace = self._create_workspace()

        root_layout.addWidget(sidebar)
        root_layout.addWidget(workspace, 1)

        self.setCentralWidget(root)

    def _create_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(245)

        logo_title = QLabel("MORLOCK")
        logo_title.setObjectName("sidebarBrand")

        logo_subtitle = QLabel("PLANPRO")
        logo_subtitle.setObjectName("sidebarBrandSub")

        self.project_status_label = QLabel("Kein Projekt geöffnet")
        self.project_status_label.setObjectName("sidebarProjectStatus")
        self.project_status_label.setWordWrap(True)

        self.nav_buttons: dict[str, QPushButton] = {}

        navigation = [
            ("Dashboard", "Dashboard"),
            ("Projekte", "Projekte"),
            ("Räume", "Räume"),
            ("Gebäude / Bauteile", "Gebäude"),
            ("Heizlast", "Heizlast"),
            ("Heizflächen", "Heizflächen"),
            ("Hydraulischer Abgleich", "Hydraulik"),
            ("Kundenmappe", "Kundenmappe"),
            ("Einstellungen", "Einstellungen"),
        ]

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 20, 18, 20)
        sidebar_layout.setSpacing(7)

        sidebar_layout.addWidget(logo_title)
        sidebar_layout.addWidget(logo_subtitle)
        sidebar_layout.addSpacing(14)
        sidebar_layout.addWidget(self.project_status_label)
        sidebar_layout.addSpacing(12)

        for button_text, page_name in navigation:
            button = QPushButton(button_text)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.clicked.connect(
                lambda checked=False, name=page_name: self._show_page(name)
            )
            sidebar_layout.addWidget(button)
            self.nav_buttons[page_name] = button

        sidebar_layout.addStretch()

        new_project_button = QPushButton("Neues Projekt")
        new_project_button.setObjectName("sidebarPrimaryButton")
        new_project_button.clicked.connect(self.create_project)

        open_project_button = QPushButton("Projekt öffnen")
        open_project_button.setObjectName("sidebarSecondaryButton")
        open_project_button.clicked.connect(self.open_project)

        sidebar_layout.addWidget(new_project_button)
        sidebar_layout.addWidget(open_project_button)

        return sidebar

    def _create_workspace(self) -> QWidget:
        workspace = QWidget()
        workspace.setObjectName("workspace")

        workspace_layout = QVBoxLayout(workspace)
        workspace_layout.setContentsMargins(0, 0, 0, 0)
        workspace_layout.setSpacing(0)

        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar.setFixedHeight(72)

        topbar_layout = QHBoxLayout(topbar)
        topbar_layout.setContentsMargins(26, 0, 26, 0)

        self.topbar_title = QLabel("Dashboard")
        self.topbar_title.setObjectName("topbarTitle")

        self.topbar_project = QLabel("Kein Projekt geöffnet")
        self.topbar_project.setObjectName("topbarProject")

        topbar_layout.addWidget(self.topbar_title)
        topbar_layout.addStretch()
        topbar_layout.addWidget(self.topbar_project)

        self.pages = QStackedWidget()
        self.pages.setObjectName("pageStack")

        self.page_map: dict[str, QWidget] = {
            "Dashboard": DashboardPage(),
            "Projekte": PlaceholderPage(
                "Projekte",
                "Projekte anlegen, öffnen und später bearbeiten oder archivieren.",
            ),
            "Räume": PlaceholderPage(
                "Räume",
                "Raumdaten, Solltemperaturen und Heizlasten verwalten.",
            ),
            "Gebäude": PlaceholderPage(
                "Gebäude und Bauteile",
                "Gebäudehülle, U-Werte, Fenster und angrenzende Bereiche erfassen.",
            ),
            "Heizlast": PlaceholderPage(
                "Heizlast",
                "Raumweise Heizlastberechnung nach den hinterlegten Planungsdaten.",
            ),
            "Heizflächen": PlaceholderPage(
                "Heizflächen",
                "Heizkörper, Fußboden-, Wand- und Deckenheizung auslegen.",
            ),
            "Hydraulik": PlaceholderPage(
                "Hydraulischer Abgleich",
                "Volumenströme, Ventilvoreinstellungen und Pumpendaten berechnen.",
            ),
            "Kundenmappe": PlaceholderPage(
                "Kundenmappe",
                "Projektunterlagen im Morlock-Design als PDF ausgeben.",
            ),
            "Einstellungen": PlaceholderPage(
                "Einstellungen",
                "Firmendaten, Logo und Standardwerte verwalten.",
            ),
        }

        for page in self.page_map.values():
            self.pages.addWidget(page)

        workspace_layout.addWidget(topbar)
        workspace_layout.addWidget(self.pages, 1)

        return workspace

    def _show_page(self, page_name: str) -> None:
        if page_name == "Projekte":
            self.open_project()
            return

        if page_name == "Räume":
            self.open_rooms()
            return

        if page_name == "Kundenmappe":
            self.create_report()
            return

        if page_name == "Einstellungen":
            self.open_settings()
            return

        page = self.page_map.get(page_name)
        if page is None:
            return

        self.pages.setCurrentWidget(page)
        self.topbar_title.setText(page_name)

        for name, button in self.nav_buttons.items():
            button.setChecked(name == page_name)

    def _set_current_project(self, project_id: int) -> None:
        project = ProjectService.get(project_id)
        if not project:
            QMessageBox.critical(
                self,
                "Projekt nicht gefunden",
                "Das Projekt konnte nicht geladen werden.",
            )
            return

        self.current_project_id = project_id
        self.current_project = project

        project_text = (
            f'{project["project_number"]} – {project["customer"]}'
        )
        self.project_status_label.setText(project_text)
        self.topbar_project.setText(project_text)

        rooms = RoomService.list_for_project(project_id)
        total_load_w = sum(
            float(room.get("heating_load_w", 0.0))
            for room in rooms
        )

        dashboard = self.page_map["Dashboard"]
        if isinstance(dashboard, DashboardPage):
            dashboard.update_project_summary(
                project_text=project_text,
                room_count=len(rooms),
                heating_load_kw=total_load_w / 1000,
            )

        self._show_page("Dashboard")

    def create_project(self) -> None:
        dialog = ProjectDialog(self)
        if dialog.exec() and dialog.created_project_id:
            self._set_current_project(dialog.created_project_id)

    def open_project(self) -> None:
        dialog = ProjectSelectionDialog(self)
        if dialog.exec() and dialog.selected_project_id:
            self._set_current_project(dialog.selected_project_id)

    def open_rooms(self) -> None:
        if self.current_project_id is None:
            QMessageBox.warning(
                self,
                "Kein Projekt geöffnet",
                "Bitte lege zuerst ein Projekt an oder öffne ein vorhandenes Projekt.",
            )
            return

        dialog = RoomManagementDialog(
            project_id=self.current_project_id,
            parent=self,
        )
        dialog.exec()
        self._set_current_project(self.current_project_id)

    def create_report(self) -> None:
        if self.current_project_id is None:
            QMessageBox.warning(
                self,
                "Kein Projekt geöffnet",
                "Bitte öffne zuerst ein Projekt.",
            )
            return

        try:
            output_path = ReportGenerator.create_project_report(
                self.current_project_id
            )
        except Exception as error:
            QMessageBox.critical(
                self,
                "Fehler bei der PDF-Erstellung",
                f"Die Kundenmappe konnte nicht erstellt werden:\n\n{error}",
            )
            return

        answer = QMessageBox.question(
            self,
            "Kundenmappe erstellt",
            f"Die PDF wurde erstellt:\n\n{output_path}\n\n"
            "Soll der Ausgabeordner geöffnet werden?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:
            os.startfile(str(Path(output_path).parent))

    def open_settings(self) -> None:
        dialog = SettingsDialog(self)
        dialog.exec()
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "app\ui\main_window.py") -Content $mainWindow

$theme = @'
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
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "app\styles\theme.py") -Content $theme

$uiTest = @'
from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow


def test_main_window_can_be_created() -> None:
    app = QApplication.instance() or QApplication([])
    window = MainWindow()

    assert window.windowTitle() == "Morlock PlanPro v0.5.0"
    assert "Dashboard" in window.page_map

    window.close()
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "tests\test_main_window.py") -Content $uiTest

Write-Host ""
Write-Host "UI Upgrade v0.5.0 wurde eingespielt." -ForegroundColor Green
Write-Host "Jetzt ausführen:"
Write-Host "  python -m pytest"
Write-Host "  python .\start.py"
