from __future__ import annotations

from typing import Any

from app.database.connection import get_connection
from app.database.material_catalog_schema import (
    ensure_material_catalog_schema,
)
from app.models.material_model import (
    MaterialCategory,
    MaterialModel,
)


class MaterialService:
    @staticmethod
    def list_all(
        *,
        include_inactive: bool = False,
        category: MaterialCategory | None = None,
    ) -> list[MaterialModel]:
        ensure_material_catalog_schema()

        query = """
            SELECT *
            FROM materials
            WHERE 1 = 1
        """
        params: list[Any] = []

        if not include_inactive:
            query += " AND is_active = 1"

        if category is not None:
            query += " AND category = ?"
            params.append(category.value)

        query += " ORDER BY category, name, manufacturer, product_name"

        with get_connection() as connection:
            rows = connection.execute(query, params).fetchall()

        return [
            MaterialService._row_to_model(dict(row))
            for row in rows
        ]

    @staticmethod
    def get(material_id: int) -> MaterialModel | None:
        ensure_material_catalog_schema()

        with get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM materials WHERE id = ?",
                (material_id,),
            ).fetchone()

        return (
            MaterialService._row_to_model(dict(row))
            if row
            else None
        )

    @staticmethod
    def create(
        material: MaterialModel,
        *,
        is_user_defined: bool = True,
    ) -> int:
        ensure_material_catalog_schema()

        errors = material.validate()
        if errors:
            raise ValueError("\n".join(errors))

        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO materials (
                    name,
                    category,
                    thermal_conductivity_w_mk,
                    density_kg_m3,
                    specific_heat_capacity_j_kgk,
                    manufacturer,
                    product_name,
                    notes,
                    is_active,
                    is_user_defined
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (
                    material.name,
                    material.category.value,
                    material.thermal_conductivity_w_mk,
                    material.density_kg_m3,
                    material.specific_heat_capacity_j_kgk,
                    material.manufacturer,
                    material.product_name,
                    material.notes,
                    1 if is_user_defined else 0,
                ),
            )
            return int(cursor.lastrowid)

    @staticmethod
    def update(material_id: int, material: MaterialModel) -> None:
        ensure_material_catalog_schema()

        errors = material.validate()
        if errors:
            raise ValueError("\n".join(errors))

        with get_connection() as connection:
            connection.execute(
                """
                UPDATE materials
                SET name = ?,
                    category = ?,
                    thermal_conductivity_w_mk = ?,
                    density_kg_m3 = ?,
                    specific_heat_capacity_j_kgk = ?,
                    manufacturer = ?,
                    product_name = ?,
                    notes = ?
                WHERE id = ?
                """,
                (
                    material.name,
                    material.category.value,
                    material.thermal_conductivity_w_mk,
                    material.density_kg_m3,
                    material.specific_heat_capacity_j_kgk,
                    material.manufacturer,
                    material.product_name,
                    material.notes,
                    material_id,
                ),
            )

    @staticmethod
    def set_active(material_id: int, is_active: bool) -> None:
        ensure_material_catalog_schema()

        with get_connection() as connection:
            connection.execute(
                """
                UPDATE materials
                SET is_active = ?
                WHERE id = ?
                """,
                (1 if is_active else 0, material_id),
            )

    @staticmethod
    def search(search_text: str) -> list[MaterialModel]:
        ensure_material_catalog_schema()

        pattern = f"%{search_text.strip()}%"

        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT *
                FROM materials
                WHERE is_active = 1
                  AND (
                    name LIKE ?
                    OR manufacturer LIKE ?
                    OR product_name LIKE ?
                    OR category LIKE ?
                  )
                ORDER BY category, name
                """,
                (pattern, pattern, pattern, pattern),
            ).fetchall()

        return [
            MaterialService._row_to_model(dict(row))
            for row in rows
        ]

    @staticmethod
    def seed_starter_catalog() -> int:
        """
        Insert a small editable starter catalog.

        The values are placeholders for software testing and must be
        verified against the intended technical source before use in
        customer calculations.
        """
        ensure_material_catalog_schema()

        starter_materials = [
            MaterialModel(
                id=None,
                name="Mauerwerk Beispiel",
                category=MaterialCategory.MASONRY,
                thermal_conductivity_w_mk=0.12,
                notes="Starterwert – vor fachlicher Verwendung prüfen.",
            ),
            MaterialModel(
                id=None,
                name="Stahlbeton Beispiel",
                category=MaterialCategory.CONCRETE,
                thermal_conductivity_w_mk=2.10,
                notes="Starterwert – vor fachlicher Verwendung prüfen.",
            ),
            MaterialModel(
                id=None,
                name="Dämmstoff WLG 035 Beispiel",
                category=MaterialCategory.INSULATION,
                thermal_conductivity_w_mk=0.035,
                notes="Starterwert – vor fachlicher Verwendung prüfen.",
            ),
            MaterialModel(
                id=None,
                name="Innenputz Beispiel",
                category=MaterialCategory.PLASTER,
                thermal_conductivity_w_mk=0.70,
                notes="Starterwert – vor fachlicher Verwendung prüfen.",
            ),
            MaterialModel(
                id=None,
                name="Gipskarton Beispiel",
                category=MaterialCategory.BOARD,
                thermal_conductivity_w_mk=0.25,
                notes="Starterwert – vor fachlicher Verwendung prüfen.",
            ),
        ]

        inserted = 0

        for material in starter_materials:
            try:
                MaterialService.create(
                    material,
                    is_user_defined=False,
                )
                inserted += 1
            except Exception as error:
                if "UNIQUE constraint failed" not in str(error):
                    raise

        return inserted

    @staticmethod
    def _row_to_model(row: dict[str, Any]) -> MaterialModel:
        return MaterialModel(
            id=int(row["id"]),
            name=str(row["name"]),
            category=MaterialCategory(str(row["category"])),
            thermal_conductivity_w_mk=float(
                row["thermal_conductivity_w_mk"]
            ),
            density_kg_m3=(
                float(row["density_kg_m3"])
                if row["density_kg_m3"] is not None
                else None
            ),
            specific_heat_capacity_j_kgk=(
                float(row["specific_heat_capacity_j_kgk"])
                if row["specific_heat_capacity_j_kgk"] is not None
                else None
            ),
            manufacturer=str(row["manufacturer"]),
            product_name=str(row["product_name"]),
            notes=str(row["notes"]),
        )
