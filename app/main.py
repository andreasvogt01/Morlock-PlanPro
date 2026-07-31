import logging
import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from app.database.migrations import run_migrations
from app.services.backup_service import create_database_backup
from app.ui.main_window import MainWindow
from app.utils.logging_config import initialize_logging


LOGGER = logging.getLogger(__name__)


def main() -> None:
    initialize_logging()
    LOGGER.info("Morlock PlanPro wird gestartet.")

    try:
        create_database_backup()
        run_migrations()
    except Exception:
        LOGGER.exception("Fehler wÃ¤hrend der Startvorbereitung.")
        app = QApplication.instance() or QApplication(sys.argv)
        QMessageBox.critical(
            None,
            "Startfehler",
            "Die Datenbank konnte nicht vorbereitet werden.\n\n"
            "Details stehen in logs\\morlock_planpro.log.",
        )
        raise

    app = QApplication(sys.argv)
    app.setApplicationName("Morlock PlanPro")
    app.setApplicationVersion("0.4.1")

    window = MainWindow()
    window.show()

    exit_code = app.exec()
    LOGGER.info("Morlock PlanPro wurde beendet.")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()