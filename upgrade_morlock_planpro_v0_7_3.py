from __future__ import annotations

from pathlib import Path

ROOT = Path.cwd()

if not (ROOT / "start.py").exists() or not (ROOT / "app").exists():
    raise SystemExit(
        "Bitte dieses Skript im Projektordner neben start.py ausführen."
    )


def write_file(relative_path: str, content: str) -> None:
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


write_file(
    "app/services/heatload_service.py",
    """from __future__ import annotations

from typing import Any

from app.calculations.room import (
    RoomHeatLoadInput,
    RoomHeatLoadResult,
    calculate_building_heat_load,
)
from app.calculations.transmission import TransmissionSurface
from app.services.building_service import BuildingService
from app.services.component_service import ComponentService
from app.services.project_service import ProjectService
from app.services.room_service import RoomService


def _surface_from_assignment(
    assignment: dict[str, Any],
    indoor_temperature_c: float,
    outdoor_temperature_c: float,
    thermal_bridge_allowance_w_m2k: float,
) -> TransmissionSurface:
    adjacent_temperature = assignment.get("adjacent_temperature_c")
    if adjacent_temperature is None:
        adjacent_temperature = outdoor_temperature_c

    return TransmissionSurface(
        name=str(assignment["component_name"]),
        area_m2=float(assignment["area_m2"]),
        u_value_w_m2k=float(assignment["u_value"]),
        indoor_temperature_c=indoor_temperature_c,
        adjacent_temperature_c=float(adjacent_temperature),
        thermal_bridge_allowance_w_m2k=(
            thermal_bridge_allowance_w_m2k
        ),
    )


def build_room_input(
    room: dict[str, Any],
    assignments: list[dict[str, Any]],
    outdoor_temperature_c: float,
    air_change_per_h: float,
    thermal_bridge_allowance_w_m2k: float,
) -> RoomHeatLoadInput:
    indoor_temperature_c = float(room["temperature_c"])

    surfaces = tuple(
        _surface_from_assignment(
            assignment=assignment,
            indoor_temperature_c=indoor_temperature_c,
            outdoor_temperature_c=outdoor_temperature_c,
            thermal_bridge_allowance_w_m2k=(
                thermal_bridge_allowance_w_m2k
            ),
        )
        for assignment in assignments
    )

    return RoomHeatLoadInput(
        room_name=str(room["room_name"]),
        area_m2=float(room["area_m2"]),
        volume_m3=float(room["volume_m3"]),
        indoor_temperature_c=indoor_temperature_c,
        outdoor_temperature_c=outdoor_temperature_c,
        air_change_per_h=air_change_per_h,
        surfaces=surfaces,
    )


class HeatLoadService:
    @staticmethod
    def calculate_project(
        project_id: int,
    ) -> tuple[list[RoomHeatLoadResult], float]:
        project = ProjectService.get(project_id)
        if not project:
            raise ValueError("Projekt nicht gefunden.")

        building = BuildingService.get(project_id)
        rooms = RoomService.list_for_project(project_id)

        outdoor_temperature_c = float(
            project["outdoor_temperature_c"]
        )
        air_change_per_h = float(
            building["air_change_per_h"]
        )
        thermal_bridge_allowance = float(
            building["thermal_bridge_allowance"]
        )

        room_inputs: list[RoomHeatLoadInput] = []

        for room in rooms:
            assignments = ComponentService.list_room_assignments(
                int(room["id"])
            )
            room_inputs.append(
                build_room_input(
                    room=room,
                    assignments=assignments,
                    outdoor_temperature_c=outdoor_temperature_c,
                    air_change_per_h=air_change_per_h,
                    thermal_bridge_allowance_w_m2k=(
                        thermal_bridge_allowance
                    ),
                )
            )

        return calculate_building_heat_load(room_inputs)

    @staticmethod
    def save_results(
        rooms: list[dict[str, Any]],
        results: list[RoomHeatLoadResult],
    ) -> None:
        room_ids_by_name: dict[str, list[int]] = {}

        for room in rooms:
            room_ids_by_name.setdefault(
                str(room["room_name"]),
                [],
            ).append(int(room["id"]))

        for result in results:
            room_ids = room_ids_by_name.get(result.room_name, [])
            if not room_ids:
                continue

            room_id = room_ids.pop(0)
            RoomService.update_heating_load(
                room_id=room_id,
                heating_load_w=result.total_heat_load_w,
            )
""",
)

write_file(
    "app/dialogs/heatload_dialog.py",
    """from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from app.services.building_service import BuildingService
from app.services.heatload_service import HeatLoadService
from app.services.project_service import ProjectService
from app.services.room_service import RoomService
from app.styles.theme import APP_STYLE


class HeatLoadDialog(QDialog):
    def __init__(self, project_id: int, parent=None) -> None:
        super().__init__(parent)

        self.project_id = project_id
        self.project = ProjectService.get(project_id)
        self.building = BuildingService.get(project_id)
        self.rooms = RoomService.list_for_project(project_id)
        self.results = []

        self.setWindowTitle("Heizlastberechnung")
        self.resize(1180, 680)

        self._create_interface()
        self.setStyleSheet(APP_STYLE)
        self.calculate()

    def _create_interface(self) -> None:
        title = QLabel("Heizlastberechnung")
        title.setObjectName("dialogTitle")

        project_text = (
            f'Normaußentemperatur: '
            f'{float(self.project["outdoor_temperature_c"]):.1f} °C'
            if self.project
            else "Projekt nicht gefunden"
        )

        building_text = (
            f'Luftwechsel: '
            f'{float(self.building["air_change_per_h"]):.2f} 1/h   |   '
            f'Wärmebrückenzuschlag: '
            f'{float(self.building["thermal_bridge_allowance"]):.3f} W/(m²K)'
        )

        info_label = QLabel(
            project_text + "\n" + building_text
        )
        info_label.setWordWrap(True)
        info_label.setObjectName("summaryLabel")

        notice = QLabel(
            "Die Berechnung übernimmt Luftwechsel und "
            "Wärmebrückenzuschlag aus den Gebäudedaten sowie "
            "Flächen, U-Werte und angrenzende Temperaturen aus "
            "den Raum-Bauteil-Zuordnungen."
        )
        notice.setWordWrap(True)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            [
                "Raum",
                "Fläche [m²]",
                "Bauteile",
                "Transmission [W]",
                "Lüftung [W]",
                "Gesamt [W]",
                "Spezifisch [W/m²]",
            ]
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        calculate_button = QPushButton("Neu berechnen")
        details_button = QPushButton("Rechenweg anzeigen")
        save_button = QPushButton("Werte in Räume übernehmen")
        close_button = QPushButton("Schließen")

        calculate_button.setObjectName("primaryButton")
        details_button.setObjectName("secondaryButton")
        save_button.setObjectName("saveButton")
        close_button.setObjectName("secondaryButton")

        calculate_button.clicked.connect(self.calculate)
        details_button.clicked.connect(self.show_details)
        save_button.clicked.connect(self.save_results)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        buttons.addWidget(calculate_button)
        buttons.addWidget(details_button)
        buttons.addStretch()
        buttons.addWidget(save_button)
        buttons.addWidget(close_button)

        self.total_label = QLabel()
        self.total_label.setObjectName("summaryLabel")

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(info_label)
        layout.addWidget(notice)
        layout.addLayout(buttons)
        layout.addWidget(self.table)
        layout.addWidget(self.total_label)

    def calculate(self) -> None:
        try:
            self.results, total_heat_load_w = (
                HeatLoadService.calculate_project(
                    self.project_id
                )
            )
        except Exception as error:
            QMessageBox.critical(
                self,
                "Fehler bei der Heizlastberechnung",
                str(error),
            )
            self.results = []
            return

        self.rooms = RoomService.list_for_project(self.project_id)
        self.table.setRowCount(len(self.results))

        total_area_m2 = 0.0

        for row_index, result in enumerate(self.results):
            component_count = len(result.transmission_results)
            total_area_m2 += result.area_m2

            values = [
                result.room_name,
                f"{result.area_m2:.2f}",
                str(component_count),
                f"{result.transmission_heat_loss_w:.0f}",
                f"{result.ventilation_heat_loss_w:.0f}",
                f"{result.total_heat_load_w:.0f}",
                f"{result.specific_heat_load_w_m2:.1f}",
            ]

            for column_index, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column_index > 0:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight
                        | Qt.AlignmentFlag.AlignVCenter
                    )
                self.table.setItem(
                    row_index,
                    column_index,
                    item,
                )

        specific_total = (
            total_heat_load_w / total_area_m2
            if total_area_m2 > 0
            else 0.0
        )

        self.total_label.setText(
            f"Gebäudeheizlast: "
            f"{total_heat_load_w / 1000:.2f} kW   |   "
            f"Fläche: {total_area_m2:.2f} m²   |   "
            f"Spezifisch: {specific_total:.1f} W/m²"
        )

        self.table.resizeColumnsToContents()

    def show_details(self) -> None:
        row = self.table.currentRow()

        if row < 0 or row >= len(self.results):
            QMessageBox.warning(
                self,
                "Kein Raum ausgewählt",
                "Bitte wähle zuerst einen Raum aus.",
            )
            return

        result = self.results[row]

        lines = [
            result.room_name,
            "",
            "Transmissionswärmeverluste:",
        ]

        if result.transmission_results:
            for surface in result.transmission_results:
                lines.append(
                    f"- {surface.name}: "
                    f"{surface.area_m2:.2f} m² × "
                    f"{surface.corrected_u_value_w_m2k:.3f} W/(m²K) × "
                    f"{surface.temperature_difference_k:.1f} K "
                    f"= {surface.heat_loss_w:.1f} W"
                )
        else:
            lines.append(
                "- Keine Bauteile zugeordnet"
            )

        lines.extend(
            [
                "",
                f"Transmission gesamt: "
                f"{result.transmission_heat_loss_w:.1f} W",
                f"Lüftung gesamt: "
                f"{result.ventilation_heat_loss_w:.1f} W",
                "",
                f"Raumheizlast: "
                f"{result.total_heat_load_w:.1f} W",
                f"Spezifisch: "
                f"{result.specific_heat_load_w_m2:.1f} W/m²",
            ]
        )

        QMessageBox.information(
            self,
            "Rechenweg",
            "\n".join(lines),
        )

    def save_results(self) -> None:
        if not self.results:
            QMessageBox.warning(
                self,
                "Keine Berechnung",
                "Bitte berechne zuerst die Heizlast.",
            )
            return

        HeatLoadService.save_results(
            rooms=self.rooms,
            results=self.results,
        )

        QMessageBox.information(
            self,
            "Heizlast gespeichert",
            "Die berechneten Raumheizlasten wurden übernommen.",
        )
""",
)

write_file(
    "tests/test_heatload_service.py",
    """from app.services.heatload_service import build_room_input


def test_build_room_input_uses_building_values() -> None:
    room = {
        "room_name": "Wohnzimmer",
        "area_m2": 20.0,
        "volume_m3": 50.0,
        "temperature_c": 20.0,
    }
    assignments = [
        {
            "component_name": "Außenwand",
            "area_m2": 10.0,
            "u_value": 0.24,
            "adjacent_temperature_c": -10.0,
        }
    ]

    result = build_room_input(
        room=room,
        assignments=assignments,
        outdoor_temperature_c=-10.0,
        air_change_per_h=0.50,
        thermal_bridge_allowance_w_m2k=0.05,
    )

    assert result.air_change_per_h == 0.50
    assert len(result.surfaces) == 1
    assert (
        result.surfaces[0].thermal_bridge_allowance_w_m2k
        == 0.05
    )


def test_missing_adjacent_temperature_uses_outdoor_temperature() -> None:
    room = {
        "room_name": "Wohnzimmer",
        "area_m2": 20.0,
        "volume_m3": 50.0,
        "temperature_c": 20.0,
    }
    assignments = [
        {
            "component_name": "Fenster",
            "area_m2": 3.0,
            "u_value": 1.0,
            "adjacent_temperature_c": None,
        }
    ]

    result = build_room_input(
        room=room,
        assignments=assignments,
        outdoor_temperature_c=-12.0,
        air_change_per_h=0.50,
        thermal_bridge_allowance_w_m2k=0.0,
    )

    assert result.surfaces[0].adjacent_temperature_c == -12.0
""",
)

print("Heizlast-Engine wurde mit der Oberfläche verbunden.")
print("Jetzt ausführen:")
print("  python -m pytest")
print("  python .\\start.py")
