from app.services.backup_service import create_database_backup


def test_backup_function_is_callable() -> None:
    result = create_database_backup()
    assert result is None or result.exists()