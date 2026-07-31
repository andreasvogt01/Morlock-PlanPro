from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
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

from app.services.component_service import ComponentService
from app.styles.theme import APP_STYLE


class ComponentInputDialog(QDialog):
    def __init__(self, data: dict | None = None, parent=None) -> None:
        super().__init__(parent)
        self.data = data or {}

        self.setWindowTitle("Bauteil bearbeiten")
        self.setMinimumWidth(500)

        self.name_input = QLineEdit()

        self.type_input = QComboBox()
        self.type_input.addItems(
            [
                "Außenwand",
                "Fenster",
                "Außentür",
                "Dach",
                "Dach/Gaube",
                "Decke gegen Keller",
                "Boden gegen Erdreich",
                "Innenbauteil",
                "Sonstiges",
            ]
        )

        self.u_value_input = QDoubleSpinBox()
        self.u_value_input.setRange(0.01, 10.0)
        self.u_value_input.setDecimals(3)
        self.u_value_input.setSuffix(" W/(m²K)")

        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(90)

        form = QFormLayout()
        form.addRow("Bezeichnung:", self.name_input)
        form.addRow("Bauteilart:", self.type_input)
        form.addRow("U-Wert:", self.u_value_input)
        form.addRow("Hinweis:", self.notes_input)

        save_button = QPushButton("Übernehmen")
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
        layout.addLayout(form)
        layout.addLayout(buttons)

        self._load_data()
        self.setStyleSheet(APP_STYLE)

    def _load_data(self) -> None:
        if not self.data:
            return

        self.name_input.setText(self.data.get("name", ""))
        self.type_input.setCurrentText(
            self.data.get("component_type", "Außenwand")
        )
        self.u_value_input.setValue(float(self.data.get("u_value", 0.24)))
        self.notes_input.setPlainText(self.data.get("notes", ""))

    def _validate_and_accept(self) -> None:
        if not self.name_input.text().strip():
            QMessageBox.warning(
                self,
                "Bezeichnung fehlt",
                "Bitte gib eine Bauteilbezeichnung ein.",
            )
            return
        self.accept()

    def get_data(self) -> dict:
        return {
            "name": self.name_input.text().strip(),
            "component_type": self.type_input.currentText(),
            "u_value": self.u_value_input.value(),
            "notes": self.notes_input.toPlainText().strip(),
        }


class ComponentManagementDialog(QDialog):
    def __init__(self, project_id: int, parent=None) -> None:
        super().__init__(parent)
        self.project_id = project_id
        self.components: list[dict] = []

        self.setWindowTitle("Gebäude und Bauteile")
        self.resize(950, 580)

        title = QLabel("Bauteilkatalog")
        title.setObjectName("dialogTitle")

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Bezeichnung", "Bauteilart", "U-Wert", "Hinweis"]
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
        self.table.doubleClicked.connect(self.edit_component)

        standard_button = QPushButton("Standardbauteile anlegen")
        add_button = QPushButton("Bauteil hinzufügen")
        edit_button = QPushButton("Bauteil bearbeiten")
        delete_button = QPushButton("Bauteil löschen")
        close_button = QPushButton("Schließen")

        standard_button.setObjectName("secondaryButton")
        add_button.setObjectName("primaryButton")
        edit_button.setObjectName("primaryButton")
        delete_button.setObjectName("dangerButton")
        close_button.setObjectName("secondaryButton")

        standard_button.clicked.connect(self.create_standards)
        add_button.clicked.connect(self.add_component)
        edit_button.clicked.connect(self.edit_component)
        delete_button.clicked.connect(self.delete_component)
        close_button.clicked.connect(self.accept)

        buttons = QHBoxLayout()
        buttons.addWidget(standard_button)
        buttons.addWidget(add_button)
        buttons.addWidget(edit_button)
        buttons.addWidget(delete_button)
        buttons.addStretch()
        buttons.addWidget(close_button)

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(self.table)
        layout.addLayout(buttons)

        self.setStyleSheet(APP_STYLE)
        self._refresh()

    def _refresh(self) -> None:
        self.components = ComponentService.list_for_project(self.project_id)
        self.table.setRowCount(len(self.components))

        for row_index, component in enumerate(self.components):
            values = [
                component["id"],
                component["name"],
                component["component_type"],
                f'{component["u_value"]:.3f}',
                component["notes"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column_index == 3:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight |
                        Qt.AlignmentFlag.AlignVCenter
                    )
                self.table.setItem(row_index, column_index, item)

        self.table.setColumnHidden(0, True)
        self.table.resizeColumnsToContents()

    def create_standards(self) -> None:
        ComponentService.create_standard_components(self.project_id)
        self._refresh()

    def add_component(self) -> None:
        dialog = ComponentInputDialog(parent=self)
        if dialog.exec():
            ComponentService.create(
                self.project_id,
                dialog.get_data(),
            )
            self._refresh()

    def edit_component(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(
                self,
                "Kein Bauteil ausgewählt",
                "Bitte wähle zuerst ein Bauteil aus.",
            )
            return

        component = self.components[row]
        dialog = ComponentInputDialog(component, self)

        if dialog.exec():
            ComponentService.update(
                component["id"],
                dialog.get_data(),
            )
            self._refresh()

    def delete_component(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(
                self,
                "Kein Bauteil ausgewählt",
                "Bitte wähle zuerst ein Bauteil aus.",
            )
            return

        component = self.components[row]
        answer = QMessageBox.question(
            self,
            "Bauteil löschen",
            f'Soll „{component["name"]}“ wirklich gelöscht werden?',
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            ComponentService.delete(component["id"])
            self._refresh()