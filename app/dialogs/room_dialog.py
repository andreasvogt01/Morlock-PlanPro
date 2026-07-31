from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox,
    QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
    QVBoxLayout,
)

from app.services.room_service import RoomService
from app.styles.theme import APP_STYLE


class RoomInputDialog(QDialog):
    def __init__(self, room_data: dict | None = None, parent=None) -> None:
        super().__init__(parent)
        self.room_data = room_data or {}

        self.setWindowTitle("Raum bearbeiten")
        self.setMinimumWidth(480)

        self._create_fields()
        self._create_layout()
        self._load_data()
        self.setStyleSheet(APP_STYLE)

    def _create_fields(self) -> None:
        self.floor_input = QComboBox()
        self.floor_input.addItems(
            ["Untergeschoss", "Erdgeschoss", "Obergeschoss",
             "Dachgeschoss", "Sonstiges"]
        )
        self.floor_input.setCurrentText("Erdgeschoss")

        self.room_number_input = QLineEdit()
        self.room_name_input = QLineEdit()

        self.area_input = QDoubleSpinBox()
        self.area_input.setRange(0.0, 1000.0)
        self.area_input.setDecimals(2)
        self.area_input.setSuffix(" m²")

        self.volume_input = QDoubleSpinBox()
        self.volume_input.setRange(0.0, 5000.0)
        self.volume_input.setDecimals(2)
        self.volume_input.setSuffix(" m³")

        self.temperature_input = QDoubleSpinBox()
        self.temperature_input.setRange(5.0, 35.0)
        self.temperature_input.setDecimals(1)
        self.temperature_input.setValue(20.0)
        self.temperature_input.setSuffix(" °C")

        self.heating_load_input = QDoubleSpinBox()
        self.heating_load_input.setRange(0.0, 100000.0)
        self.heating_load_input.setDecimals(0)
        self.heating_load_input.setSuffix(" W")

        self.heating_type_input = QComboBox()
        self.heating_type_input.addItems(
            ["Wand-/Deckenheizung", "Heizkörper",
             "Wand-/Deckenheizung + Heizkörper",
             "Fußbodenheizung", "Sonstiges"]
        )

    def _create_layout(self) -> None:
        title = QLabel("Raumdaten")
        title.setObjectName("dialogTitle")

        group = QGroupBox("Raum")
        form = QFormLayout()
        form.addRow("Geschoss:", self.floor_input)
        form.addRow("Raum-Nr.:", self.room_number_input)
        form.addRow("Raumbezeichnung:", self.room_name_input)
        form.addRow("Fläche:", self.area_input)
        form.addRow("Volumen:", self.volume_input)
        form.addRow("Solltemperatur:", self.temperature_input)
        form.addRow("Heizlast:", self.heating_load_input)
        form.addRow("Wärmeübergabe:", self.heating_type_input)
        group.setLayout(form)

        buttons = QDialogButtonBox()
        save_button = QPushButton("Übernehmen")
        cancel_button = QPushButton("Abbrechen")
        save_button.setObjectName("primaryButton")
        cancel_button.setObjectName("secondaryButton")
        buttons.addButton(
            save_button,
            QDialogButtonBox.ButtonRole.AcceptRole,
        )
        buttons.addButton(
            cancel_button,
            QDialogButtonBox.ButtonRole.RejectRole,
        )
        save_button.clicked.connect(self._validate_and_accept)
        cancel_button.clicked.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addWidget(group)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def _load_data(self) -> None:
        if not self.room_data:
            return

        self.floor_input.setCurrentText(
            self.room_data.get("floor", "Erdgeschoss")
        )
        self.room_number_input.setText(
            self.room_data.get("room_number", "")
        )
        self.room_name_input.setText(
            self.room_data.get("room_name", "")
        )
        self.area_input.setValue(
            float(self.room_data.get("area_m2", 0))
        )
        self.volume_input.setValue(
            float(self.room_data.get("volume_m3", 0))
        )
        self.temperature_input.setValue(
            float(self.room_data.get("temperature_c", 20))
        )
        self.heating_load_input.setValue(
            float(self.room_data.get("heating_load_w", 0))
        )
        self.heating_type_input.setCurrentText(
            self.room_data.get(
                "heating_type",
                "Wand-/Deckenheizung",
            )
        )

    def _validate_and_accept(self) -> None:
        if not self.room_name_input.text().strip():
            QMessageBox.warning(
                self,
                "Raumbezeichnung fehlt",
                "Bitte gib eine Raumbezeichnung ein.",
            )
            return

        if self.area_input.value() <= 0:
            QMessageBox.warning(
                self,
                "Fläche fehlt",
                "Bitte gib eine Fläche größer als 0 m² ein.",
            )
            return

        self.accept()

    def get_data(self) -> dict:
        return {
            "floor": self.floor_input.currentText(),
            "room_number": self.room_number_input.text().strip(),
            "room_name": self.room_name_input.text().strip(),
            "area_m2": self.area_input.value(),
            "volume_m3": self.volume_input.value(),
            "temperature_c": self.temperature_input.value(),
            "heating_load_w": self.heating_load_input.value(),
            "heating_type": self.heating_type_input.currentText(),
        }


class RoomManagementDialog(QDialog):
    def __init__(self, project_id: int, parent=None) -> None:
        super().__init__(parent)
        self.project_id = project_id
        self.rooms: list[dict] = []

        self.setWindowTitle("Raumverwaltung")
        self.resize(1100, 620)

        self._create_interface()
        self._refresh()
        self.setStyleSheet(APP_STYLE)

    def _create_interface(self) -> None:
        title = QLabel("Raumverwaltung")
        title.setObjectName("dialogTitle")

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Geschoss", "Nr.", "Raum", "Fläche [m²]",
             "Volumen [m³]", "Temperatur [°C]",
             "Heizlast [W]", "Wärmeübergabe"]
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
        self.table.doubleClicked.connect(self.edit_room)

        add_button = QPushButton("Raum hinzufügen")
        edit_button = QPushButton("Raum bearbeiten")
        delete_button = QPushButton("Raum löschen")
        close_button = QPushButton("Schließen")
        add_button.setObjectName("primaryButton")
        edit_button.setObjectName("primaryButton")
        delete_button.setObjectName("dangerButton")
        close_button.setObjectName("secondaryButton")

        add_button.clicked.connect(self.add_room)
        edit_button.clicked.connect(self.edit_room)
        delete_button.clicked.connect(self.delete_room)
        close_button.clicked.connect(self.accept)

        button_layout = QHBoxLayout()
        button_layout.addWidget(add_button)
        button_layout.addWidget(edit_button)
        button_layout.addWidget(delete_button)
        button_layout.addStretch()
        button_layout.addWidget(close_button)

        self.summary_label = QLabel()
        self.summary_label.setObjectName("summaryLabel")

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addWidget(self.summary_label)
        layout.addLayout(button_layout)
        self.setLayout(layout)

    def _refresh(self) -> None:
        self.rooms = RoomService.list_for_project(self.project_id)
        self.table.setRowCount(len(self.rooms))

        for row_index, room in enumerate(self.rooms):
            values = [
                room["id"],
                room["floor"],
                room["room_number"] or "",
                room["room_name"],
                f'{room["area_m2"]:.2f}',
                f'{room["volume_m3"]:.2f}',
                f'{room["temperature_c"]:.1f}',
                f'{room["heating_load_w"]:.0f}',
                room["heating_type"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index in {4, 5, 6, 7}:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight |
                        Qt.AlignmentFlag.AlignVCenter
                    )
                self.table.setItem(
                    row_index,
                    column_index,
                    item,
                )

        self.table.setColumnHidden(0, True)
        self.table.resizeColumnsToContents()
        self._update_summary()

    def _update_summary(self) -> None:
        total_area = sum(room["area_m2"] for room in self.rooms)
        total_volume = sum(room["volume_m3"] for room in self.rooms)
        total_load = sum(
            room["heating_load_w"] for room in self.rooms
        )
        specific = total_load / total_area if total_area else 0

        self.summary_label.setText(
            f"Räume: {len(self.rooms)}   |   "
            f"Fläche: {total_area:.2f} m²   |   "
            f"Volumen: {total_volume:.2f} m³   |   "
            f"Heizlast: {total_load / 1000:.2f} kW   |   "
            f"Spezifisch: {specific:.1f} W/m²"
        )

    def add_room(self) -> None:
        dialog = RoomInputDialog(parent=self)
        if dialog.exec():
            RoomService.create(
                self.project_id,
                dialog.get_data(),
            )
            self._refresh()

    def edit_room(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(
                self,
                "Kein Raum ausgewählt",
                "Bitte wähle zuerst einen Raum aus.",
            )
            return

        room = self.rooms[row]
        dialog = RoomInputDialog(
            room_data=room,
            parent=self,
        )

        if dialog.exec():
            RoomService.update(
                room["id"],
                dialog.get_data(),
            )
            self._refresh()

    def delete_room(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(
                self,
                "Kein Raum ausgewählt",
                "Bitte wähle zuerst einen Raum aus.",
            )
            return

        room = self.rooms[row]
        answer = QMessageBox.question(
            self,
            "Raum löschen",
            f'Soll der Raum „{room["room_name"]}“ '
            "wirklich gelöscht werden?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:
            RoomService.delete(room["id"])
            self._refresh()
