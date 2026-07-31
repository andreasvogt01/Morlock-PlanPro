import sqlite3
from datetime import date

from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox,
    QFormLayout, QGroupBox, QLabel, QLineEdit, QMessageBox,
    QPushButton, QSpinBox, QVBoxLayout,
)

from app.services.project_service import ProjectService
from app.styles.theme import APP_STYLE


class ProjectDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.created_project_id: int | None = None

        self.setWindowTitle("Neues Projekt")
        self.setMinimumWidth(620)

        self._create_fields()
        self._create_layout()
        self.setStyleSheet(APP_STYLE)

    def _create_fields(self) -> None:
        self.project_number_input = QLineEdit(
            f"{date.today().year}-{date.today().strftime('%m%d')}-001"
        )
        self.customer_input = QLineEdit()
        self.street_input = QLineEdit()
        self.postcode_input = QLineEdit()
        self.city_input = QLineEdit()
        self.editor_input = QLineEdit("Andreas Vogt")

        self.construction_year_input = QSpinBox()
        self.construction_year_input.setRange(1800, 2100)
        self.construction_year_input.setValue(2000)

        self.heated_area_input = QDoubleSpinBox()
        self.heated_area_input.setRange(0.0, 10000.0)
        self.heated_area_input.setDecimals(2)
        self.heated_area_input.setSuffix(" m²")

        self.outdoor_temperature_input = QDoubleSpinBox()
        self.outdoor_temperature_input.setRange(-30.0, 20.0)
        self.outdoor_temperature_input.setDecimals(1)
        self.outdoor_temperature_input.setValue(-12.0)
        self.outdoor_temperature_input.setSuffix(" °C")

        self.basement_input = QComboBox()
        self.basement_input.addItems(
            ["nicht vorhanden", "unbeheizt",
             "teilweise beheizt", "beheizt"]
        )
        self.basement_input.setCurrentText("unbeheizt")

        self.basement_temperature_input = QDoubleSpinBox()
        self.basement_temperature_input.setRange(0.0, 25.0)
        self.basement_temperature_input.setDecimals(1)
        self.basement_temperature_input.setValue(15.0)
        self.basement_temperature_input.setSuffix(" °C")

        self.attic_input = QComboBox()
        self.attic_input.addItems(
            ["nicht vorhanden", "unbeheizt", "beheizt"]
        )
        self.attic_input.setCurrentText("unbeheizt")

        self.ventilation_input = QComboBox()
        self.ventilation_input.addItems(
            ["Fensterlüftung", "Abluftanlage",
             "Wohnraumlüftung ohne WRG",
             "Wohnraumlüftung mit WRG"]
        )

    def _create_layout(self) -> None:
        title = QLabel("Neues Projekt anlegen")
        title.setObjectName("dialogTitle")

        project_group = QGroupBox("Projekt- und Kundendaten")
        project_form = QFormLayout()
        project_form.addRow("Projekt-Nr.:", self.project_number_input)
        project_form.addRow("Kunde:", self.customer_input)
        project_form.addRow("Straße / Hausnummer:", self.street_input)
        project_form.addRow("PLZ:", self.postcode_input)
        project_form.addRow("Ort:", self.city_input)
        project_form.addRow("Bearbeiter:", self.editor_input)
        project_group.setLayout(project_form)

        building_group = QGroupBox("Gebäudedaten")
        building_form = QFormLayout()
        building_form.addRow("Baujahr:", self.construction_year_input)
        building_form.addRow("Beheizte Fläche:", self.heated_area_input)
        building_form.addRow(
            "Normaußentemperatur:",
            self.outdoor_temperature_input,
        )
        building_form.addRow("Keller:", self.basement_input)
        building_form.addRow(
            "Kellertemperatur:",
            self.basement_temperature_input,
        )
        building_form.addRow("Spitzboden:", self.attic_input)
        building_form.addRow("Lüftung:", self.ventilation_input)
        building_group.setLayout(building_form)

        buttons = QDialogButtonBox()
        save_button = QPushButton("Projekt speichern")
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

        save_button.clicked.connect(self.save_project)
        cancel_button.clicked.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addWidget(project_group)
        layout.addWidget(building_group)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def _validate(self) -> bool:
        required = {
            "Projekt-Nr.": self.project_number_input.text().strip(),
            "Kunde": self.customer_input.text().strip(),
            "Straße": self.street_input.text().strip(),
            "PLZ": self.postcode_input.text().strip(),
            "Ort": self.city_input.text().strip(),
        }

        missing = [key for key, value in required.items() if not value]
        if missing:
            QMessageBox.warning(
                self,
                "Fehlende Angaben",
                "Bitte ergänze:\n\n" +
                "\n".join(f"• {item}" for item in missing),
            )
            return False

        postcode = self.postcode_input.text().strip()
        if not postcode.isdigit() or len(postcode) != 5:
            QMessageBox.warning(
                self,
                "Ungültige Postleitzahl",
                "Bitte gib eine fünfstellige Postleitzahl ein.",
            )
            return False

        if self.heated_area_input.value() <= 0:
            QMessageBox.warning(
                self,
                "Beheizte Fläche fehlt",
                "Bitte gib eine beheizte Fläche größer als 0 m² ein.",
            )
            return False

        return True

    def _collect(self) -> dict:
        return {
            "project_number": self.project_number_input.text().strip(),
            "customer": self.customer_input.text().strip(),
            "street": self.street_input.text().strip(),
            "postcode": self.postcode_input.text().strip(),
            "city": self.city_input.text().strip(),
            "editor": self.editor_input.text().strip(),
            "construction_year": self.construction_year_input.value(),
            "heated_area_m2": self.heated_area_input.value(),
            "outdoor_temperature_c":
                self.outdoor_temperature_input.value(),
            "basement": self.basement_input.currentText(),
            "basement_temperature_c":
                self.basement_temperature_input.value(),
            "attic": self.attic_input.currentText(),
            "ventilation": self.ventilation_input.currentText(),
        }

    def save_project(self) -> None:
        if not self._validate():
            return

        try:
            self.created_project_id = ProjectService.create(
                self._collect()
            )
        except sqlite3.IntegrityError:
            QMessageBox.warning(
                self,
                "Projekt-Nr. bereits vorhanden",
                "Bitte verwende eine andere Projekt-Nr.",
            )
            return
        except sqlite3.Error as error:
            QMessageBox.critical(
                self,
                "Datenbankfehler",
                f"Das Projekt konnte nicht gespeichert werden:\n\n{error}",
            )
            return

        QMessageBox.information(
            self,
            "Projekt gespeichert",
            "Das Projekt wurde erfolgreich gespeichert.",
        )
        self.accept()
