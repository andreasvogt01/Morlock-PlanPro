from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from app.services.component_service import ComponentService
from app.services.room_service import RoomService
from app.styles.theme import APP_STYLE


class RoomComponentAssignmentDialog(QDialog):
    def __init__(self, project_id: int, parent=None) -> None:
        super().__init__(parent)

        self.project_id = project_id
        self.rooms = RoomService.list_for_project(project_id)
        self.components = ComponentService.list_for_project(project_id)
        self.assignments: list[dict] = []

        self.setWindowTitle("Bauteile Räumen zuordnen")
        self.resize(1050, 650)

        title = QLabel("Bauteile den Räumen zuordnen")
        title.setObjectName("dialogTitle")

        self.room_input = QComboBox()
        for room in self.rooms:
            self.room_input.addItem(
                f'{room["floor"]} – {room["room_name"]}',
                room["id"],
            )
        self.room_input.currentIndexChanged.connect(self._refresh_assignments)

        self.component_input = QComboBox()
        for component in self.components:
            self.component_input.addItem(
                f'{component["name"]} | U={component["u_value"]:.3f}',
                component["id"],
            )

        self.area_input = QDoubleSpinBox()
        self.area_input.setRange(0.01, 1000.0)
        self.area_input.setDecimals(2)
        self.area_input.setSuffix(" m²")

        self.adjacent_temperature_input = QDoubleSpinBox()
        self.adjacent_temperature_input.setRange(-30.0, 35.0)
        self.adjacent_temperature_input.setDecimals(1)
        self.adjacent_temperature_input.setValue(-12.0)
        self.adjacent_temperature_input.setSuffix(" °C")

        self.orientation_input = QComboBox()
        self.orientation_input.addItems(
            ["", "Nord", "Nordost", "Ost", "Südost",
             "Süd", "Südwest", "West", "Nordwest"]
        )

        form = QFormLayout()
        form.addRow("Raum:", self.room_input)
        form.addRow("Bauteil:", self.component_input)
        form.addRow("Fläche:", self.area_input)
        form.addRow(
            "Angrenzende Temperatur:",
            self.adjacent_temperature_input,
        )
        form.addRow("Orientierung:", self.orientation_input)

        add_button = QPushButton("Zuordnung hinzufügen")
        delete_button = QPushButton("Zuordnung löschen")
        close_button = QPushButton("Schließen")
        add_button.setObjectName("primaryButton")
        delete_button.setObjectName("dangerButton")
        close_button.setObjectName("secondaryButton")
        add_button.clicked.connect(self.add_assignment)
        delete_button.clicked.connect(self.delete_assignment)
        close_button.clicked.connect(self.accept)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Bauteil", "Art", "U-Wert", "Fläche",
             "Angrenzend", "Orientierung"]
        )
        self.table.setColumnHidden(0, True)
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        buttons = QHBoxLayout()
        buttons.addWidget(add_button)
        buttons.addWidget(delete_button)
        buttons.addStretch()
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addLayout(form)
        layout.addWidget(self.table)
        layout.addLayout(buttons)

        self.setStyleSheet(APP_STYLE)
        self._refresh_assignments()

    def _current_room_id(self) -> int | None:
        value = self.room_input.currentData()
        return int(value) if value is not None else None

    def _refresh_assignments(self) -> None:
        room_id = self._current_room_id()
        if room_id is None:
            self.assignments = []
        else:
            self.assignments = ComponentService.list_room_assignments(
                room_id
            )

        self.table.setRowCount(len(self.assignments))
        for row_index, assignment in enumerate(self.assignments):
            adjacent = assignment["adjacent_temperature_c"]
            values = [
                assignment["id"],
                assignment["component_name"],
                assignment["component_type"],
                f'{assignment["u_value"]:.3f}',
                f'{assignment["area_m2"]:.2f}',
                "" if adjacent is None else f"{adjacent:.1f}",
                assignment["orientation"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index in {3, 4, 5}:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight |
                        Qt.AlignmentFlag.AlignVCenter
                    )
                self.table.setItem(row_index, column_index, item)

        self.table.setColumnHidden(0, True)
        self.table.resizeColumnsToContents()

    def add_assignment(self) -> None:
        room_id = self._current_room_id()
        component_id = self.component_input.currentData()

        if room_id is None or component_id is None:
            QMessageBox.warning(
                self,
                "Daten fehlen",
                "Bitte lege zuerst Räume und Bauteile an.",
            )
            return

        ComponentService.create_room_assignment(
            room_id=room_id,
            building_component_id=int(component_id),
            area_m2=self.area_input.value(),
            adjacent_temperature_c=
                self.adjacent_temperature_input.value(),
            orientation=self.orientation_input.currentText(),
        )
        self._refresh_assignments()

    def delete_assignment(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(
                self,
                "Keine Zuordnung ausgewählt",
                "Bitte wähle zuerst eine Zuordnung aus.",
            )
            return

        assignment = self.assignments[row]
        ComponentService.delete_room_assignment(assignment["id"])
        self._refresh_assignments()