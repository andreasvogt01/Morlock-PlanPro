param(
    [string]$ProjectRoot = (Get-Location).Path
)

$ErrorActionPreference = "Stop"

Write-Host "Morlock PlanPro - Foundation Upgrade v0.4.1" -ForegroundColor Cyan
Write-Host "Projektordner: $ProjectRoot"

function Write-Utf8File {
    param(
        [string]$Path,
        [string]$Content
    )
    $Directory = Split-Path -Parent $Path
    if ($Directory -and -not (Test-Path $Directory)) {
        New-Item -ItemType Directory -Path $Directory -Force | Out-Null
    }
    [System.IO.File]::WriteAllText(
        $Path,
        $Content,
        [System.Text.UTF8Encoding]::new($false)
    )
}

# Required folders
$folders = @(
    "app\utils",
    "app\services",
    "app\database",
    "tests",
    "docs",
    "logs",
    "backups"
)

foreach ($folder in $folders) {
    New-Item -ItemType Directory -Path (Join-Path $ProjectRoot $folder) -Force | Out-Null
}

# Keep empty runtime folders visible in Git
foreach ($folder in @("logs", "backups", "tests", "docs")) {
    $gitkeep = Join-Path $ProjectRoot "$folder\.gitkeep"
    if (-not (Test-Path $gitkeep)) {
        Write-Utf8File -Path $gitkeep -Content ""
    }
}

$loggingConfig = @'
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "morlock_planpro.log"


def initialize_logging() -> None:
    """Configure console and rotating file logging once."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger()
    if root_logger.handlers:
        return

    root_logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "app\utils\logging_config.py") -Content $loggingConfig

$backupService = @'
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
        LOGGER.info("Noch keine Datenbank vorhanden; Backup übersprungen.")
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
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "app\services\backup_service.py") -Content $backupService

$migrations = @'
import logging

from app.database.connection import get_connection, initialize_database


LOGGER = logging.getLogger(__name__)
CURRENT_SCHEMA_VERSION = 1


def run_migrations() -> None:
    """Initialize the schema and record its version for future upgrades."""
    initialize_database()

    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_version (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                version INTEGER NOT NULL
            )
            """
        )
        connection.execute(
            """
            INSERT OR IGNORE INTO schema_version (id, version)
            VALUES (1, ?)
            """,
            (CURRENT_SCHEMA_VERSION,),
        )

        row = connection.execute(
            "SELECT version FROM schema_version WHERE id = 1"
        ).fetchone()

        version = int(row["version"]) if row else 0
        if version > CURRENT_SCHEMA_VERSION:
            raise RuntimeError(
                "Die Datenbank stammt aus einer neueren Programmversion."
            )

        LOGGER.info("Datenbankschema ist aktuell: Version %s", version)
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "app\database\migrations.py") -Content $migrations

$mainPy = @'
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
        LOGGER.exception("Fehler während der Startvorbereitung.")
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
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "app\main.py") -Content $mainPy

$testDatabase = @'
from pathlib import Path

from app.database.connection import DATABASE_PATH, initialize_database
from app.database.migrations import run_migrations


def test_database_initialization() -> None:
    initialize_database()
    assert DATABASE_PATH.parent.exists()
    assert DATABASE_PATH.exists()


def test_migrations_run_without_error() -> None:
    run_migrations()
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "tests\test_database.py") -Content $testDatabase

$testBackup = @'
from app.services.backup_service import create_database_backup


def test_backup_function_is_callable() -> None:
    result = create_database_backup()
    assert result is None or result.exists()
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "tests\test_backup.py") -Content $testBackup

$devDoc = @'
# Entwicklungsablauf

## Neue Funktion beginnen

```powershell
git checkout -b feature/name-der-funktion
```

## Tests ausführen

```powershell
python -m pytest
```

## Änderungen sichern

```powershell
git add .
git commit -m "Beschreibung der Änderung"
git push -u origin feature/name-der-funktion
```

## Laufzeitdateien

- Protokoll: `logs/morlock_planpro.log`
- Datenbank: `data/morlock_planpro.sqlite3`
- Sicherungen: `backups/`
'@
Write-Utf8File -Path (Join-Path $ProjectRoot "docs\ENTWICKLUNG.md") -Content $devDoc

# Add pytest to requirements.txt if needed
$requirementsPath = Join-Path $ProjectRoot "requirements.txt"
if (-not (Test-Path $requirementsPath)) {
    Write-Utf8File -Path $requirementsPath -Content "PySide6`nreportlab`npython-docx`npillow`npytest`n"
} else {
    $requirements = Get-Content $requirementsPath -Raw
    if ($requirements -notmatch "(?m)^pytest") {
        Add-Content -Path $requirementsPath -Value "`npytest>=8,<9"
    }
}

# Extend .gitignore for runtime data while keeping placeholders
$gitignorePath = Join-Path $ProjectRoot ".gitignore"
$gitignoreAdditions = @'

logs/*
!logs/.gitkeep
backups/*
!backups/.gitkeep
'@
if (Test-Path $gitignorePath) {
    $gitignore = Get-Content $gitignorePath -Raw
    if ($gitignore -notmatch "logs/\*") {
        Add-Content -Path $gitignorePath -Value $gitignoreAdditions
    }
} else {
    Write-Utf8File -Path $gitignorePath -Content $gitignoreAdditions
}

Write-Host ""
Write-Host "Upgrade erfolgreich eingespielt." -ForegroundColor Green
Write-Host "Als Nächstes ausführen:"
Write-Host "  pip install -r requirements.txt"
Write-Host "  python -m pytest"
Write-Host "  python .\start.py"
