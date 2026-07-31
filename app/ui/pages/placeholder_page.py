from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class PlaceholderPage(QWidget):
    def __init__(
        self,
        title_text: str,
        description_text: str,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("contentPage")

        title = QLabel(title_text)
        title.setObjectName("pageTitle")

        description = QLabel(description_text)
        description.setObjectName("pageSubtitle")
        description.setWordWrap(True)

        notice = QLabel(
            "Dieses Modul wird in einem der nÃ¤chsten Entwicklungsschritte ergÃ¤nzt."
        )
        notice.setObjectName("placeholderNotice")
        notice.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(12)
        layout.addWidget(title)
        layout.addWidget(description)
        layout.addSpacing(20)
        layout.addWidget(notice)
        layout.addStretch()