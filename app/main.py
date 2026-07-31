import sys

from PySide6.QtWidgets import QApplication

from app.database.migrations import run_migrations
from app.ui.main_window import MainWindow


def main() -> None:
    run_migrations()

    app = QApplication(sys.argv)
    app.setApplicationName("Morlock PlanPro")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
