from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from app.calculations.heatload import calculate_room_heat_load
from app.services.component_service import ComponentService
from app.services.project_service import ProjectService
from app.services.room_service import RoomService
from app.styles.theme import APP_STYLE


class HeatLoadDialog(QDialog):
    def __init__(self, project_id: int, parent=None) -> None:
        super().__init__(parent)
        self.project_id = project_id
        self.project = ProjectService.get(project_id)
        self.rooms = RoomService.list_for_project(project_id)

        self.setWindowTitle("Heizlast-Grundberechnung")
        self.resize(1100, 650)

        title = QLabel("Heizlast-Grundberechnung")
        title.setObjectName("dialogTitle")

        notice = QLabel(
            "Planungsmodell: Transmission Q = U Ã— A Ã— Î”T und "
            "Lüftung Q = 0,34 Ã— n Ã— V Ã— Î”T. "
            "Dies ist noch kein vollständiger DIN-EN-12831-Nachweis."
        )
        notice.setWordWrap(True)
        notice.setObjectName("summaryLabel")

        self.air_change_input = QDoubleSpinBox()
        self.air_change_input.setRange(0.1, 2.0)
        self.air_change_input.setDecimals(2)
        self.air_change_input.setSingleStep(0.05)
        self.air_change_input.setValue(0.50)
        self.air_change_input.setSuffix(" 1/h")

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            [
                "Raum",
                "Fläche [m²]",
                "Volumen [m³]",
                "Transmission [W]",
                "Lüftung [W]",
                "Gesamt [W]",
                "Spezifisch [W/m²]",
            ]
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        calculate_button = QPushButton("Heizlast berechnen")
        save_button = QPushButton("Werte in Räume übernehmen")
        close_button = QPushButton("Schließen")
        calculate_button.setObjectName("primaryButton")
        save_button.setObjectName("saveButton")
        close_button.setObjectName("secondaryButton")

        calculate_button.clicked.connect(self.calculate)
        save_button.clicked.connect(self.save_results)
        close_button.clicked.connect(self.accept)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Luftwechsel:"))
        controls.addWidget(self.air_change_input)
        controls.addStretch()
        controls.addWidget(calculate_button)
        controls.addWidget(save_button)
        controls.addWidget(close_button)

        self.total_label = QLabel()
        self.total_label.setObjectName("summaryLabel")

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(notice)
        layout.addLayout(controls)
        layout.addWidget(self.table)
        layout.addWidget(self.total_label)

        self.results: list[dict] = []
        self.setStyleSheet(APP_STYLE)
        self.calculate()

    def calculate(self) -> None:
        if not self.project:
            return

        self.rooms = RoomService.list_for_project(self.project_id)
        self.results = []
        self.table.setRowCount(len(self.rooms))

        total_load = 0.0
        total_area = 0.0

        for row_index, room in enumerate(self.rooms):
            assignments = ComponentService.list_room_assignments(
                room["id"]
            )
            result = calculate_room_heat_load(
                room=room,
                assignments=assignments,
                outdoor_temperature_c=float(
                    self.project["outdoor_temperature_c"]
                ),
                air_change_per_h=self.air_change_input.value(),
            )
            result["room_id"] = room["id"]
            result["room_name"] = room["room_name"]
            self.results.append(result)

            area = float(room["area_m2"])
            specific = result["total_w"] / area if area else 0.0

            values = [
                room["room_name"],
                f'{area:.2f}',
                f'{room["volume_m3"]:.2f}',
                f'{result["transmission_w"]:.0f}',
                f'{result["ventilation_w"]:.0f}',
                f'{result["total_w"]:.0f}',
                f"{specific:.1f}",
            ]

            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index > 0:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight |
                        Qt.AlignmentFlag.AlignVCenter
                    )
                self.table.setItem(row_index, column_index, item)

            total_load += result["total_w"]
            total_area += area

        specific_total = total_load / total_area if total_area else 0.0
        self.total_label.setText(
            f"Gesamtheizlast: {total_load / 1000:.2f} kW   |   "
            f"Beheizte Fläche: {total_area:.2f} m²   |   "
            f"Spezifisch: {specific_total:.1f} W/m²"
        )
        self.table.resizeColumnsToContents()

    def save_results(self) -> None:
        if not self.results:
            QMessageBox.warning(
                self,
                "Keine Berechnung",
                "Bitte berechne zuerst die Heizlast.",
            )
            return

        for result in self.results:
            RoomService.update_heating_load(
                room_id=result["room_id"],
                heating_load_w=result["total_w"],
            )

        QMessageBox.information(
            self,
            "Heizlast gespeichert",
            "Die berechneten Raumheizlasten wurden übernommen.",
        )