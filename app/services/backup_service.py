import logging
import shutil
from datetime import datetime
from pathlib import Path


LOGGER = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "morlock_planpro.sqlite3"
BACKUP_DIR = BASE_DIR / "backups"
MAX_BACKUPS = 10


def create_database_backup() -> Path | None:
    """Create a timestamped database backup and retain the newest copies."""
    if not DATABASE_PATH.exists():
        LOGGER.info("Noch keine Datenbank vorhanden; Backup Ã¼bersprungen.")
        return None

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    destination = BACKUP_DIR / f"morlock_planpro_{timestamp}.sqlite3"

    shutil.copy2(DATABASE_PATH, destination)
    LOGGER.info("Datenbank-Backup erstellt: %s", destination)

    backups = sorted(
        BACKUP_DIR.glob("morlock_planpro_*.sqlite3"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    for old_backup in backups[MAX_BACKUPS:]:
        old_backup.unlink(missing_ok=True)
        LOGGER.info("Altes Backup entfernt: %s", old_backup)

    return destination