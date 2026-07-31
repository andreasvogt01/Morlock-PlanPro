from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QMessageBox, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout,
)

from app.services.project_service import ProjectService
from app.styles.theme import APP_STYLE


class ProjectSelectionDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.selected_project_id: int | None = None
        self.projects = ProjectService.list_all()

        self.setWindowTitle("Projekt öffnen")
        self.resize(850, 500)

        self._create_interface()
        self._fill_table()
        self.setStyleSheet(APP_STYLE)

    def _create_interface(self) -> None:
        title = QLabel("Projekt auswählen")
        title.setObjectName("dialogTitle")

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Projekt-Nr.", "Kunde", "Straße", "PLZ", "Ort"]
        )
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.doubleClicked.connect(self.open_selected)

        open_button = QPushButton("Projekt öffnen")
        cancel_button = QPushButton("Abbrechen")
        open_button.setObjectName("primaryButton")
        cancel_button.setObjectName("secondaryButton")
        open_button.clicked.connect(self.open_selected)
        cancel_button.clicked.connect(self.reject)

        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(open_button)
        buttons.addWidget(cancel_button)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addLayout(buttons)
        self.setLayout(layout)

    def _fill_table(self) -> None:
        self.table.setRowCount(len(self.projects))

        for row_index, project in enumerate(self.projects):
            values = [
                project["id"],
                project["project_number"],
                project["customer"],
                project["street"],
                project["postcode"],
                project["city"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index == 0:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )
                self.table.setItem(row_index, column_index, item)

        self.table.setColumnHidden(0, True)
        self.table.resizeColumnsToContents()

    def open_selected(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(
                self,
                "Kein Projekt ausgewählt",
                "Bitte wähle zuerst ein Projekt aus.",
            )
            return

        self.selected_project_id = int(
            self.table.item(row, 0).text()
        )
        self.accept()
