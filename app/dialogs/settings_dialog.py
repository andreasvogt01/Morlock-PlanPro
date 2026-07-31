from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QDialog, QFileDialog, QFormLayout, QGroupBox, QHBoxLayout,
    QLabel, QLineEdit, QMessageBox, QPushButton, QVBoxLayout,
)

from app.services.settings_service import SettingsService
from app.styles.theme import APP_STYLE


BASE_DIR = Path(__file__).resolve().parents[2]


class SettingsDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.settings = SettingsService.get()

        self.setWindowTitle("Firmeneinstellungen")
        self.setMinimumWidth(720)

        self._create_fields()
        self._create_layout()
        self._load_values()
        self.setStyleSheet(APP_STYLE)

    def _create_fields(self) -> None:
        self.company_name_input = QLineEdit()
        self.contact_name_input = QLineEdit()
        self.street_input = QLineEdit()
        self.postcode_input = QLineEdit()
        self.city_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.website_input = QLineEdit()
        self.logo_path_input = QLineEdit()
        self.logo_path_input.setReadOnly(True)

        self.logo_preview = QLabel("Kein Logo gewählt")
        self.logo_preview.setMinimumHeight(110)
        self.logo_preview.setStyleSheet(
            "border: 1px solid #cccccc; background: white; padding: 8px;"
        )

    def _create_layout(self) -> None:
        title = QLabel("Firmeneinstellungen")
        title.setObjectName("dialogTitle")

        group = QGroupBox("Morlock Heizungsbau GmbH")
        form = QFormLayout()
        form.addRow("Firmenname:", self.company_name_input)
        form.addRow("Ansprechpartner:", self.contact_name_input)
        form.addRow("Straße:", self.street_input)
        form.addRow("PLZ:", self.postcode_input)
        form.addRow("Ort:", self.city_input)
        form.addRow("Telefon:", self.phone_input)
        form.addRow("E-Mail:", self.email_input)
        form.addRow("Webseite:", self.website_input)

        logo_button = QPushButton("Logo auswählen")
        logo_button.setObjectName("secondaryButton")
        logo_button.clicked.connect(self.select_logo)

        logo_row = QHBoxLayout()
        logo_row.addWidget(self.logo_path_input)
        logo_row.addWidget(logo_button)
        form.addRow("Logo:", logo_row)
        group.setLayout(form)

        save_button = QPushButton("Einstellungen speichern")
        cancel_button = QPushButton("Abbrechen")
        save_button.setObjectName("primaryButton")
        cancel_button.setObjectName("secondaryButton")
        save_button.clicked.connect(self.save_settings)
        cancel_button.clicked.connect(self.reject)

        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(save_button)
        buttons.addWidget(cancel_button)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addWidget(group)
        layout.addWidget(self.logo_preview)
        layout.addLayout(buttons)
        self.setLayout(layout)

    def _load_values(self) -> None:
        self.company_name_input.setText(self.settings.get("company_name", ""))
        self.contact_name_input.setText(self.settings.get("contact_name", ""))
        self.street_input.setText(self.settings.get("street", ""))
        self.postcode_input.setText(self.settings.get("postcode", ""))
        self.city_input.setText(self.settings.get("city", ""))
        self.phone_input.setText(self.settings.get("phone", ""))
        self.email_input.setText(self.settings.get("email", ""))
        self.website_input.setText(self.settings.get("website", ""))
        self.logo_path_input.setText(self.settings.get("logo_path", ""))
        self._refresh_logo_preview()

    def _refresh_logo_preview(self) -> None:
        value = self.logo_path_input.text().strip()
        if not value:
            self.logo_preview.setText("Kein Logo gewählt")
            return

        logo_path = Path(value)
        if not logo_path.is_absolute():
            logo_path = BASE_DIR / logo_path

        if not logo_path.exists():
            self.logo_preview.setText(f"Logo nicht gefunden:\n{logo_path}")
            return

        pixmap = QPixmap(str(logo_path))
        self.logo_preview.setPixmap(
            pixmap.scaled(
                540,
                100,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation,
    )
)

    def select_logo(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Firmenlogo auswählen",
            str(BASE_DIR / "logos"),
            "Bilddateien (*.png *.jpg *.jpeg)",
        )
        if not file_path:
            return

        source = Path(file_path)
        destination = BASE_DIR / "logos" / source.name
        destination.parent.mkdir(parents=True, exist_ok=True)

        if source.resolve() != destination.resolve():
            destination.write_bytes(source.read_bytes())

        relative_path = destination.relative_to(BASE_DIR)
        self.logo_path_input.setText(str(relative_path).replace("\\", "/"))
        self._refresh_logo_preview()

    def save_settings(self) -> None:
        required = {
            "Firmenname": self.company_name_input.text().strip(),
            "Straße": self.street_input.text().strip(),
            "PLZ": self.postcode_input.text().strip(),
            "Ort": self.city_input.text().strip(),
        }
        missing = [name for name, value in required.items() if not value]
        if missing:
            QMessageBox.warning(
                self,
                "Fehlende Angaben",
                "Bitte ergänze:\n\n" +
                "\n".join(f"• {name}" for name in missing),
            )
            return

        SettingsService.save(
            {
                "company_name": self.company_name_input.text().strip(),
                "contact_name": self.contact_name_input.text().strip(),
                "street": self.street_input.text().strip(),
                "postcode": self.postcode_input.text().strip(),
                "city": self.city_input.text().strip(),
                "phone": self.phone_input.text().strip(),
                "email": self.email_input.text().strip(),
                "website": self.website_input.text().strip(),
                "logo_path": self.logo_path_input.text().strip(),
            }
        )

        QMessageBox.information(
            self,
            "Einstellungen gespeichert",
            "Die Firmeneinstellungen wurden gespeichert.",
        )
        self.accept()
