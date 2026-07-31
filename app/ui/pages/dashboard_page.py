from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class DashboardPage(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.setObjectName("contentPage")

        title = QLabel("Dashboard")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "ProjektÃ¼bersicht und Schnellzugriff auf die wichtigsten Funktionen"
        )
        subtitle.setObjectName("pageSubtitle")

        cards = QGridLayout()
        cards.setSpacing(16)

        card_data = [
            ("Aktuelles Projekt", "Kein Projekt geÃ¶ffnet"),
            ("RÃ¤ume", "0 RÃ¤ume erfasst"),
            ("Heizlast", "Noch keine Berechnung"),
            ("Kundenmappe", "Noch nicht erstellt"),
        ]

        self.card_value_labels: dict[str, QLabel] = {}

        for index, (heading, value) in enumerate(card_data):
            card = QFrame()
            card.setObjectName("dashboardCard")

            card_layout = QVBoxLayout(card)

            heading_label = QLabel(heading)
            heading_label.setObjectName("cardHeading")

            value_label = QLabel(value)
            value_label.setObjectName("cardValue")
            value_label.setWordWrap(True)

            card_layout.addWidget(heading_label)
            card_layout.addWidget(value_label)
            card_layout.addStretch()

            cards.addWidget(card, index // 2, index % 2)
            self.card_value_labels[heading] = value_label

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(10)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(12)
        layout.addLayout(cards)
        layout.addStretch()

    def update_project_summary(
        self,
        project_text: str,
        room_count: int = 0,
        heating_load_kw: float = 0.0,
    ) -> None:
        self.card_value_labels["Aktuelles Projekt"].setText(project_text)
        self.card_value_labels["RÃ¤ume"].setText(
            f"{room_count} RÃ¤ume erfasst"
        )
        if heating_load_kw > 0:
            self.card_value_labels["Heizlast"].setText(
                f"{heating_load_kw:.2f} kW"
            )
        else:
            self.card_value_labels["Heizlast"].setText(
                "Noch keine Berechnung"
            )