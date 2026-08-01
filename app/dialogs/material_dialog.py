from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
)

from app.models.material_model import MaterialCategory, MaterialModel
from app.services.material_service import MaterialService
from app.styles.theme import APP_STYLE


class MaterialInputDialog(QDialog):
    def __init__(
        self,
        material: MaterialModel | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.material = material
        self.setWindowTitle(
            "Material bearbeiten" if material else "Material anlegen"
        )
        self.setMinimumWidth(620)

        self._create_fields()
        self._create_layout()
        self._load_material()
        self.setStyleSheet(APP_STYLE)

    def _create_fields(self) -> None:
        self.name_input = QLineEdit()

        self.category_input = QComboBox()
        for category in MaterialCategory:
            self.category_input.addItem(category.value, category)

        self.lambda_input = QDoubleSpinBox()
        self.lambda_input.setRange(0.001, 10.0)
        self.lambda_input.setDecimals(4)
        self.lambda_input.setSingleStep(0.005)
        self.lambda_input.setSuffix(" W/(mK)")

        self.density_input = QDoubleSpinBox()
        self.density_input.setRange(0.0, 10000.0)
        self.density_input.setDecimals(1)
        self.density_input.setSpecialValueText("nicht angegeben")
        self.density_input.setSuffix(" kg/m³")

        self.heat_capacity_input = QDoubleSpinBox()
        self.heat_capacity_input.setRange(0.0, 10000.0)
        self.heat_capacity_input.setDecimals(0)
        self.heat_capacity_input.setSpecialValueText("nicht angegeben")
        self.heat_capacity_input.setSuffix(" J/(kgK)")

        self.manufacturer_input = QLineEdit()
        self.product_name_input = QLineEdit()

        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(100)

    def _create_layout(self) -> None:
        title = QLabel(
            "Material bearbeiten" if self.material else "Neues Material"
        )
        title.setObjectName("dialogTitle")

        form = QFormLayout()
        form.addRow("Bezeichnung:", self.name_input)
        form.addRow("Kategorie:", self.category_input)
        form.addRow("Wärmeleitfähigkeit λ:", self.lambda_input)
        form.addRow("Rohdichte:", self.density_input)
        form.addRow(
            "Spezifische Wärmekapazität:",
            self.heat_capacity_input,
        )
        form.addRow("Hersteller:", self.manufacturer_input)
        form.addRow("Produktname:", self.product_name_input)
        form.addRow("Hinweise:", self.notes_input)

        save_button = QPushButton("Speichern")
        cancel_button = QPushButton("Abbrechen")

        save_button.setObjectName("primaryButton")
        cancel_button.setObjectName("secondaryButton")

        save_button.clicked.connect(self._validate_and_accept)
        cancel_button.clicked.connect(self.reject)

        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(save_button)
        buttons.addWidget(cancel_button)

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addLayout(form)
        layout.addLayout(buttons)

    def _load_material(self) -> None:
        if self.material is None:
            self.lambda_input.setValue(0.035)
            return

        self.name_input.setText(self.material.name)

        index = self.category_input.findData(self.material.category)
        if index >= 0:
            self.category_input.setCurrentIndex(index)

        self.lambda_input.setValue(
            self.material.thermal_conductivity_w_mk
        )
        self.density_input.setValue(
            self.material.density_kg_m3 or 0.0
        )
        self.heat_capacity_input.setValue(
            self.material.specific_heat_capacity_j_kgk or 0.0
        )
        self.manufacturer_input.setText(
            self.material.manufacturer
        )
        self.product_name_input.setText(
            self.material.product_name
        )
        self.notes_input.setPlainText(self.material.notes)

    def _validate_and_accept(self) -> None:
        material = self.get_material()
        errors = material.validate()

        if errors:
            QMessageBox.warning(
                self,
                "Ungültige Eingaben",
                "\n".join(f"• {error}" for error in errors),
            )
            return

        self.accept()

    def get_material(self) -> MaterialModel:
        category = self.category_input.currentData()

        density = self.density_input.value()
        heat_capacity = self.heat_capacity_input.value()

        return MaterialModel(
            id=self.material.id if self.material else None,
            name=self.name_input.text().strip(),
            category=category,
            thermal_conductivity_w_mk=self.lambda_input.value(),
            density_kg_m3=density if density > 0 else None,
            specific_heat_capacity_j_kgk=(
                heat_capacity if heat_capacity > 0 else None
            ),
            manufacturer=self.manufacturer_input.text().strip(),
            product_name=self.product_name_input.text().strip(),
            notes=self.notes_input.toPlainText().strip(),
        )


class MaterialManagementDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.materials: list[MaterialModel] = []

        self.setWindowTitle("Materialkatalog")
        self.resize(1180, 680)

        self._create_interface()
        self.setStyleSheet(APP_STYLE)
        self.refresh_table()

    def _create_interface(self) -> None:
        title = QLabel("Materialkatalog")
        title.setObjectName("dialogTitle")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Material, Hersteller oder Produkt suchen"
        )
        self.search_input.textChanged.connect(self.refresh_table)

        self.category_filter = QComboBox()
        self.category_filter.addItem("Alle Kategorien", None)
        for category in MaterialCategory:
            self.category_filter.addItem(category.value, category)
        self.category_filter.currentIndexChanged.connect(
            self.refresh_table
        )

        self.show_inactive_input = QCheckBox(
            "Deaktivierte Materialien anzeigen"
        )
        self.show_inactive_input.stateChanged.connect(
            self.refresh_table
        )

        filters = QHBoxLayout()
        filters.addWidget(QLabel("Suche:"))
        filters.addWidget(self.search_input, 1)
        filters.addWidget(QLabel("Kategorie:"))
        filters.addWidget(self.category_filter)
        filters.addWidget(self.show_inactive_input)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            [
                "ID",
                "Bezeichnung",
                "Kategorie",
                "λ [W/(mK)]",
                "Rohdichte [kg/m³]",
                "Wärmekapazität [J/(kgK)]",
                "Hersteller",
                "Produkt",
            ]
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
        self.table.doubleClicked.connect(self.edit_material)

        seed_button = QPushButton("Starterkatalog anlegen")
        add_button = QPushButton("Material hinzufügen")
        edit_button = QPushButton("Material bearbeiten")
        deactivate_button = QPushButton("Aktivieren / Deaktivieren")
        close_button = QPushButton("Schließen")

        seed_button.setObjectName("secondaryButton")
        add_button.setObjectName("primaryButton")
        edit_button.setObjectName("primaryButton")
        deactivate_button.setObjectName("dangerButton")
        close_button.setObjectName("secondaryButton")

        seed_button.clicked.connect(self.seed_catalog)
        add_button.clicked.connect(self.add_material)
        edit_button.clicked.connect(self.edit_material)
        deactivate_button.clicked.connect(self.toggle_active)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        buttons.addWidget(seed_button)
        buttons.addWidget(add_button)
        buttons.addWidget(edit_button)
        buttons.addWidget(deactivate_button)
        buttons.addStretch()
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addLayout(filters)
        layout.addWidget(self.table)
        layout.addLayout(buttons)

    def refresh_table(self) -> None:
        search_text = self.search_input.text().strip()
        category = self.category_filter.currentData()

        if search_text:
            materials = MaterialService.search(search_text)
            if category is not None:
                materials = [
                    material
                    for material in materials
                    if material.category == category
                ]
        else:
            materials = MaterialService.list_all(
                include_inactive=self.show_inactive_input.isChecked(),
                category=category,
            )

        self.materials = materials
        self.table.setRowCount(len(materials))

        for row_index, material in enumerate(materials):
            values = [
                material.id or "",
                material.display_name,
                material.category.value,
                f"{material.thermal_conductivity_w_mk:.4f}",
                (
                    f"{material.density_kg_m3:.1f}"
                    if material.density_kg_m3 is not None
                    else ""
                ),
                (
                    f"{material.specific_heat_capacity_j_kgk:.0f}"
                    if material.specific_heat_capacity_j_kgk is not None
                    else ""
                ),
                material.manufacturer,
                material.product_name,
            ]

            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))

                if column_index in {3, 4, 5}:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight
                        | Qt.AlignmentFlag.AlignVCenter
                    )

                self.table.setItem(
                    row_index,
                    column_index,
                    item,
                )

        self.table.setColumnHidden(0, True)
        self.table.resizeColumnsToContents()

    def _selected_material(self) -> MaterialModel | None:
        row = self.table.currentRow()

        if row < 0 or row >= len(self.materials):
            QMessageBox.warning(
                self,
                "Kein Material ausgewählt",
                "Bitte wähle zuerst ein Material aus.",
            )
            return None

        return self.materials[row]

    def seed_catalog(self) -> None:
        inserted = MaterialService.seed_starter_catalog()

        QMessageBox.information(
            self,
            "Starterkatalog",
            (
                f"{inserted} Materialien wurden angelegt."
                if inserted
                else "Der Starterkatalog ist bereits vorhanden."
            ),
        )

        self.refresh_table()

    def add_material(self) -> None:
        dialog = MaterialInputDialog(parent=self)

        if dialog.exec():
            try:
                MaterialService.create(dialog.get_material())
            except Exception as error:
                QMessageBox.critical(
                    self,
                    "Material konnte nicht gespeichert werden",
                    str(error),
                )
                return

            self.refresh_table()

    def edit_material(self) -> None:
        material = self._selected_material()
        if material is None or material.id is None:
            return

        dialog = MaterialInputDialog(
            material=material,
            parent=self,
        )

        if dialog.exec():
            try:
                MaterialService.update(
                    material.id,
                    dialog.get_material(),
                )
            except Exception as error:
                QMessageBox.critical(
                    self,
                    "Material konnte nicht gespeichert werden",
                    str(error),
                )
                return

            self.refresh_table()

    def toggle_active(self) -> None:
        material = self._selected_material()
        if material is None or material.id is None:
            return

        # Standardansicht enthält nur aktive Materialien.
        # Wird ein dort sichtbares Material umgeschaltet, wird es deaktiviert.
        # In der Ansicht mit inaktiven Materialien wird der Status anhand
        # einer erneuten Abfrage bestimmt.
        all_materials = MaterialService.list_all(
            include_inactive=True
        )
        active_materials = MaterialService.list_all(
            include_inactive=False
        )

        active_ids = {
            item.id
            for item in active_materials
            if item.id is not None
        }

        new_status = material.id not in active_ids
        MaterialService.set_active(
            material.id,
            new_status,
        )

        self.refresh_table()
