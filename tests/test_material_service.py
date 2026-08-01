from unittest.mock import patch

from app.models.material_model import (
    MaterialCategory,
    MaterialModel,
)
from app.services.material_service import MaterialService


def test_material_row_is_converted_to_model() -> None:
    row = {
        "id": 1,
        "name": "EPS Beispiel",
        "category": "Dämmstoff",
        "thermal_conductivity_w_mk": 0.035,
        "density_kg_m3": 20.0,
        "specific_heat_capacity_j_kgk": 1450.0,
        "manufacturer": "",
        "product_name": "",
        "notes": "",
    }

    model = MaterialService._row_to_model(row)

    assert model.id == 1
    assert model.category == MaterialCategory.INSULATION
    assert model.thermal_conductivity_w_mk == 0.035


def test_invalid_material_is_rejected() -> None:
    material = MaterialModel(
        id=None,
        name="",
        category=MaterialCategory.OTHER,
        thermal_conductivity_w_mk=0.0,
    )

    with patch(
        "app.services.material_service.ensure_material_catalog_schema"
    ):
        try:
            MaterialService.create(material)
        except ValueError as error:
            assert "Materialbezeichnung fehlt." in str(error)
        else:
            raise AssertionError("ValueError wurde nicht ausgelöst.")


def test_search_pattern_is_trimmed() -> None:
    class FakeConnection:
        def execute(self, query, params):
            assert params == (
                "%EPS%",
                "%EPS%",
                "%EPS%",
                "%EPS%",
            )
            return self

        def fetchall(self):
            return []

    class Context:
        def __enter__(self):
            return FakeConnection()

        def __exit__(self, exc_type, exc, tb):
            return False

    with patch(
        "app.services.material_service.ensure_material_catalog_schema"
    ), patch(
        "app.services.material_service.get_connection",
        return_value=Context(),
    ):
        assert MaterialService.search("  EPS  ") == []
