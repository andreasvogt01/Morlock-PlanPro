import os
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QLabel, QMainWindow, QMessageBox, QPushButton,
    QVBoxLayout, QWidget,
)

from app.dialogs.project_dialog import ProjectDialog
from app.dialogs.project_selection_dialog import ProjectSelectionDialog
from app.dialogs.room_dialog import RoomManagementDialog
from app.dialogs.settings_dialog import SettingsDialog
from app.pdf.report_generator import ReportGenerator
from app.services.project_service import ProjectService
from app.styles.theme import APP_STYLE


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.current_project_id: int | None = None
        self.current_project: dict | None = None

        self.setWindowTitle("Morlock PlanPro v0.4.0")
        self.resize(900, 680)

        self._create_interface()
        self.setStyleSheet(APP_STYLE)

    def _create_interface(self) -> None:
        title = QLabel("MORLOCK PLANPRO")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("mainTitle")

        subtitle = QLabel(
            "Heizlastberechnung und hydraulischer Abgleich"
        )
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setObjectName("subtitle")

        self.status_label = QLabel("Kein Projekt geöffnet")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setObjectName("statusLabel")

        new_button = QPushButton("Neues Projekt")
        open_button = QPushButton("Projekt öffnen")
        rooms_button = QPushButton("Räume bearbeiten")
        report_button = QPushButton("Kundenmappe erstellen")
        settings_button = QPushButton("Firmeneinstellungen")
        exit_button = QPushButton("Beenden")

        new_button.clicked.connect(self.create_project)
        open_button.clicked.connect(self.open_project)
        rooms_button.clicked.connect(self.open_rooms)
        report_button.clicked.connect(self.create_report)
        settings_button.clicked.connect(self.open_settings)
        exit_button.clicked.connect(self.close)

        buttons = [
            new_button, open_button, rooms_button,
            report_button, settings_button, exit_button,
        ]
        for button in buttons:
            button.setObjectName("menuButton")

        layout = QVBoxLayout()
        layout.setContentsMargins(180, 45, 180, 65)
        layout.setSpacing(15)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.status_label)
        layout.addSpacing(15)

        for button in buttons:
            layout.addWidget(button)

        container = QWidget()
        container.setObjectName("mainContainer")
        container.setLayout(layout)
        self.setCentralWidget(container)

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
        self.status_label.setText(
            f'Aktuelles Projekt: '
            f'{project["project_number"]} – '
            f'{project["customer"]}'
        )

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
                "Bitte lege zuerst ein Projekt an "
                "oder öffne ein vorhandenes Projekt.",
            )
            return

        dialog = RoomManagementDialog(
            project_id=self.current_project_id,
            parent=self,
        )
        dialog.exec()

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
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:
            os.startfile(str(Path(output_path).parent))

    def open_settings(self) -> None:
        dialog = SettingsDialog(self)
        dialog.exec()
