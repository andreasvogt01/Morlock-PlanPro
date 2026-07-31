from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFormLayout,
    QGroupBox, QHBoxLayout, QLabel, QMessageBox, QPushButton,
    QSpinBox, QTextEdit, QVBoxLayout,
)

from app.dialogs.components_dialog import ComponentManagementDialog
from app.dialogs.room_component_dialog import RoomComponentAssignmentDialog
from app.services.building_service import BuildingService
from app.styles.theme import APP_STYLE


class BuildingDialog(QDialog):
    def __init__(self, project_id: int, parent=None) -> None:
        super().__init__(parent)
        self.project_id = project_id
        self.profile = BuildingService.get(project_id)

        self.setWindowTitle("Gebäude")
        self.setMinimumWidth(720)

        self._create_fields()
        self._create_layout()
        self._load_profile()
        self.setStyleSheet(APP_STYLE)

    def _create_fields(self) -> None:
        self.building_type_input = QComboBox()
        self.building_type_input.addItems(
            [
                "Einfamilienhaus", "Zweifamilienhaus",
                "Mehrfamilienhaus", "Gewerbe", "Industrie", "Sonstiges",
            ]
        )

        self.detached_input = QCheckBox("Freistehendes Gebäude")
        self.number_of_floors_input = QSpinBox()
        self.number_of_floors_input.setRange(1, 20)

        self.room_height_input = QDoubleSpinBox()
        self.room_height_input.setRange(1.80, 8.00)
        self.room_height_input.setDecimals(2)
        self.room_height_input.setSuffix(" m")

        self.heated_volume_input = QDoubleSpinBox()
        self.heated_volume_input.setRange(0.0, 100000.0)
        self.heated_volume_input.setDecimals(2)
        self.heated_volume_input.setSuffix(" m³")

        self.indoor_temperature_input = QDoubleSpinBox()
        self.indoor_temperature_input.setRange(5.0, 35.0)
        self.indoor_temperature_input.setDecimals(1)
        self.indoor_temperature_input.setSuffix(" °C")

        self.thermal_bridge_input = QDoubleSpinBox()
        self.thermal_bridge_input.setRange(0.0, 1.0)
        self.thermal_bridge_input.setDecimals(3)
        self.thermal_bridge_input.setSuffix(" W/(m²K)")

        self.air_change_input = QDoubleSpinBox()
        self.air_change_input.setRange(0.1, 3.0)
        self.air_change_input.setDecimals(2)
        self.air_change_input.setSuffix(" 1/h")

        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(100)

    def _create_layout(self) -> None:
        title = QLabel("Gebäudedaten")
        title.setObjectName("dialogTitle")

        group = QGroupBox("Allgemeine Gebäudedaten")
        form = QFormLayout()
        form.addRow("Gebäudeart:", self.building_type_input)
        form.addRow("", self.detached_input)
        form.addRow("Anzahl Geschosse:", self.number_of_floors_input)
        form.addRow("Standard-Raumhöhe:", self.room_height_input)
        form.addRow("Beheiztes Volumen:", self.heated_volume_input)
        form.addRow("Standard-Innentemperatur:", self.indoor_temperature_input)
        form.addRow("Wärmebrückenzuschlag:", self.thermal_bridge_input)
        form.addRow("Luftwechsel:", self.air_change_input)
        form.addRow("Hinweise:", self.notes_input)
        group.setLayout(form)

        save_button = QPushButton("Gebäudedaten speichern")
        components_button = QPushButton("Bauteilkatalog öffnen")
        assignment_button = QPushButton("Bauteile Räumen zuordnen")
        close_button = QPushButton("Schließen")

        save_button.setObjectName("primaryButton")
        components_button.setObjectName("primaryButton")
        assignment_button.setObjectName("primaryButton")
        close_button.setObjectName("secondaryButton")

        save_button.clicked.connect(self.save_profile)
        components_button.clicked.connect(self.open_components)
        assignment_button.clicked.connect(self.open_assignments)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        buttons.addWidget(save_button)
        buttons.addWidget(components_button)
        buttons.addWidget(assignment_button)
        buttons.addStretch()
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(group)
        layout.addLayout(buttons)

    def _load_profile(self) -> None:
        self.building_type_input.setCurrentText(self.profile["building_type"])
        self.detached_input.setChecked(bool(self.profile["detached"]))
        self.number_of_floors_input.setValue(
            int(self.profile["number_of_floors"])
        )
        self.room_height_input.setValue(
            float(self.profile["standard_room_height_m"])
        )
        self.heated_volume_input.setValue(
            float(self.profile["heated_volume_m3"])
        )
        self.indoor_temperature_input.setValue(
            float(self.profile["design_indoor_temperature_c"])
        )
        self.thermal_bridge_input.setValue(
            float(self.profile["thermal_bridge_allowance"])
        )
        self.air_change_input.setValue(
            float(self.profile["air_change_per_h"])
        )
        self.notes_input.setPlainText(self.profile["notes"])

    def save_profile(self) -> None:
        BuildingService.save(
            self.project_id,
            {
                "building_type": self.building_type_input.currentText(),
                "detached": self.detached_input.isChecked(),
                "number_of_floors": self.number_of_floors_input.value(),
                "standard_room_height_m": self.room_height_input.value(),
                "heated_volume_m3": self.heated_volume_input.value(),
                "design_indoor_temperature_c":
                    self.indoor_temperature_input.value(),
                "thermal_bridge_allowance":
                    self.thermal_bridge_input.value(),
                "air_change_per_h": self.air_change_input.value(),
                "notes": self.notes_input.toPlainText().strip(),
            },
        )
        QMessageBox.information(
            self,
            "Gebäudedaten gespeichert",
            "Die Gebäudedaten wurden gespeichert.",
        )

    def open_components(self) -> None:
        ComponentManagementDialog(
            project_id=self.project_id,
            parent=self,
        ).exec()

    def open_assignments(self) -> None:
        RoomComponentAssignmentDialog(
            project_id=self.project_id,
            parent=self,
        ).exec()
