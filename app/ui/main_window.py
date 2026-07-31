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

        self.project_status_label = QLabel("Kein Projekt geÃ¶ffnet")
        self.project_status_label.setObjectName("sidebarProjectStatus")
        self.project_status_label.setWordWrap(True)

        self.nav_buttons: dict[str, QPushButton] = {}

        navigation = [
            ("Dashboard", "Dashboard"),
            ("Projekte", "Projekte"),
            ("RÃ¤ume", "RÃ¤ume"),
            ("GebÃ¤ude / Bauteile", "GebÃ¤ude"),
            ("Heizlast", "Heizlast"),
            ("HeizflÃ¤chen", "HeizflÃ¤chen"),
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

        open_project_button = QPushButton("Projekt Ã¶ffnen")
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

        self.topbar_project = QLabel("Kein Projekt geÃ¶ffnet")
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
                "Projekte anlegen, Ã¶ffnen und spÃ¤ter bearbeiten oder archivieren.",
            ),
            "RÃ¤ume": PlaceholderPage(
                "RÃ¤ume",
                "Raumdaten, Solltemperaturen und Heizlasten verwalten.",
            ),
            "GebÃ¤ude": PlaceholderPage(
                "GebÃ¤ude und Bauteile",
                "GebÃ¤udehÃ¼lle, U-Werte, Fenster und angrenzende Bereiche erfassen.",
            ),
            "Heizlast": PlaceholderPage(
                "Heizlast",
                "Raumweise Heizlastberechnung nach den hinterlegten Planungsdaten.",
            ),
            "HeizflÃ¤chen": PlaceholderPage(
                "HeizflÃ¤chen",
                "HeizkÃ¶rper, FuÃŸboden-, Wand- und Deckenheizung auslegen.",
            ),
            "Hydraulik": PlaceholderPage(
                "Hydraulischer Abgleich",
                "VolumenstrÃ¶me, Ventilvoreinstellungen und Pumpendaten berechnen.",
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

        if page_name == "RÃ¤ume":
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
            f'{project["project_number"]} â€“ {project["customer"]}'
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
                "Kein Projekt geÃ¶ffnet",
                "Bitte lege zuerst ein Projekt an oder Ã¶ffne ein vorhandenes Projekt.",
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
                "Kein Projekt geÃ¶ffnet",
                "Bitte Ã¶ffne zuerst ein Projekt.",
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
            "Soll der Ausgabeordner geÃ¶ffnet werden?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:
            os.startfile(str(Path(output_path).parent))

    def open_settings(self) -> None:
        dialog = SettingsDialog(self)
        dialog.exec()