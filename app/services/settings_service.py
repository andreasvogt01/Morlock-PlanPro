from typing import Any

from app.database.connection import get_connection


class SettingsService:
    @staticmethod
    def get() -> dict[str, Any]:
        with get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM company_settings WHERE id = 1"
            ).fetchone()
        return dict(row) if row else {}

    @staticmethod
    def save(data: dict[str, Any]) -> None:
        with get_connection() as connection:
            connection.execute(
                '''
                UPDATE company_settings
                SET company_name = ?,
                    contact_name = ?,
                    street = ?,
                    postcode = ?,
                    city = ?,
                    phone = ?,
                    email = ?,
                    website = ?,
                    logo_path = ?
                WHERE id = 1
                ''',
                (
                    data["company_name"],
                    data["contact_name"],
                    data["street"],
                    data["postcode"],
                    data["city"],
                    data["phone"],
                    data["email"],
                    data["website"],
                    data["logo_path"],
                ),
            )
