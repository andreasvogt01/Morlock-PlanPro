import pytest

from app.models.material_model import (
    MaterialCategory,
    MaterialModel,
)


def test_valid_material() -> None:
    material = MaterialModel(
        id=1,
        name="EPS 035",
        category=MaterialCategory.INSULATION,
        thermal_conductivity_w_mk=0.035,
        density_kg_m3=20.0,
        specific_heat_capacity_j_kgk=1450.0,
    )

    assert material.is_valid
    assert material.validate() == []


def test_display_name_with_manufacturer_and_product() -> None:
    material = MaterialModel(
        id=1,
        name="Poroton T12",
        category=MaterialCategory.MASONRY,
        thermal_conductivity_w_mk=0.12,
        manufacturer="Wienerberger",
        product_name="Poroton T12",
    )

    assert material.display_name == "Wienerberger Poroton T12"


def test_display_name_falls_back_to_name() -> None:
    material = MaterialModel(
        id=1,
        name="Beton normal",
        category=MaterialCategory.CONCRETE,
        thermal_conductivity_w_mk=2.10,
    )

    assert material.display_name == "Beton normal"


@pytest.mark.parametrize(
    ("field", "value", "expected_message"),
    [
        (
            "name",
            "",
            "Materialbezeichnung fehlt.",
        ),
        (
            "thermal_conductivity_w_mk",
            0.0,
            "Die Wärmeleitfähigkeit muss größer als 0 W/(mK) sein.",
        ),
        (
            "density_kg_m3",
            -1.0,
            "Die Rohdichte muss größer als 0 kg/m³ sein.",
        ),
        (
            "specific_heat_capacity_j_kgk",
            -1.0,
            "Die spezifische Wärmekapazität muss größer als 0 J/(kgK) sein.",
        ),
    ],
)
def test_invalid_material_values(
    field: str,
    value,
    expected_message: str,
) -> None:
    data = {
        "id": 1,
        "name": "Testmaterial",
        "category": MaterialCategory.OTHER,
        "thermal_conductivity_w_mk": 0.10,
        "density_kg_m3": 100.0,
        "specific_heat_capacity_j_kgk": 1000.0,
    }
    data[field] = value

    material = MaterialModel(**data)

    assert not material.is_valid
    assert expected_message in material.validate()
