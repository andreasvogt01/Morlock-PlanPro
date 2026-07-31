from PySide6.QtCore import Qt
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
from app.services.heatload_validation_service import (
    HeatLoadValidationService,
)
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
        self.validation_results = []

        self.setWindowTitle("Heizlastberechnung")
        self.resize(1240, 720)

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

        self.validation_label = QLabel()
        self.validation_label.setWordWrap(True)
        self.validation_label.setObjectName("summaryLabel")

        notice = QLabel(
            "Die Berechnung übernimmt Luftwechsel und "
            "Wärmebrückenzuschlag aus den Gebäudedaten sowie "
            "Flächen, U-Werte und angrenzende Temperaturen aus "
            "den Raum-Bauteil-Zuordnungen."
        )
        notice.setWordWrap(True)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            [
                "Status",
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
        validation_button = QPushButton("Fehlende Daten anzeigen")
        details_button = QPushButton("Rechenweg anzeigen")
        save_button = QPushButton("Werte in Räume übernehmen")
        close_button = QPushButton("Schließen")

        calculate_button.setObjectName("primaryButton")
        validation_button.setObjectName("secondaryButton")
        details_button.setObjectName("secondaryButton")
        save_button.setObjectName("saveButton")
        close_button.setObjectName("secondaryButton")

        calculate_button.clicked.connect(self.calculate)
        validation_button.clicked.connect(self.show_validation_details)
        details_button.clicked.connect(self.show_details)
        save_button.clicked.connect(self.save_results)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        buttons.addWidget(calculate_button)
        buttons.addWidget(validation_button)
        buttons.addWidget(details_button)
        buttons.addStretch()
        buttons.addWidget(save_button)
        buttons.addWidget(close_button)

        self.total_label = QLabel()
        self.total_label.setObjectName("summaryLabel")

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(info_label)
        layout.addWidget(self.validation_label)
        layout.addWidget(notice)
        layout.addLayout(buttons)
        layout.addWidget(self.table)
        layout.addWidget(self.total_label)

    def calculate(self) -> None:
        self.validation_results = (
            HeatLoadValidationService.validate_project(
                self.project_id
            )
        )

        ready_count, total_count = (
            HeatLoadValidationService.get_project_summary(
                self.validation_results
            )
        )

        if total_count == 0:
            self.validation_label.setText(
                "Keine Räume vorhanden."
            )
        elif ready_count == total_count:
            self.validation_label.setText(
                f"Prüfung: {ready_count} von {total_count} Räumen "
                "sind vollständig."
            )
        else:
            self.validation_label.setText(
                f"Prüfung: {ready_count} von {total_count} Räumen "
                "sind vollständig. Fehlende Daten bitte prüfen."
            )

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

        validation_by_name = {
            result.room_name: result
            for result in self.validation_results
        }

        total_area_m2 = 0.0

        for row_index, result in enumerate(self.results):
            component_count = len(result.transmission_results)
            total_area_m2 += result.area_m2

            validation = validation_by_name.get(result.room_name)
            status = (
                "OK"
                if validation and validation.is_ready
                else "Prüfen"
            )

            values = [
                status,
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

                if column_index == 0:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )
                elif column_index > 1:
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

    def show_validation_details(self) -> None:
        incomplete = [
            result
            for result in self.validation_results
            if not result.is_ready
        ]

        if not incomplete:
            QMessageBox.information(
                self,
                "Datenprüfung",
                "Alle Räume sind vollständig.",
            )
            return

        lines = ["Folgende Angaben fehlen oder sind unplausibel:", ""]

        for result in incomplete:
            lines.append(result.room_name)

            for message in result.messages:
                lines.append(f"- {message}")

            lines.append("")

        QMessageBox.warning(
            self,
            "Datenprüfung",
            "\n".join(lines),
        )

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
            lines.append("- Keine Bauteile zugeordnet")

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
        incomplete = [
            result
            for result in self.validation_results
            if not result.is_ready
        ]

        if incomplete:
            answer = QMessageBox.question(
                self,
                "Unvollständige Eingaben",
                "Mindestens ein Raum enthält unvollständige Daten. "
                "Sollen die aktuellen Ergebnisse trotzdem übernommen werden?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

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
