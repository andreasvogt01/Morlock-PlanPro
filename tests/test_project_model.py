from app.models.project_model import (
    BuildingComponentModel,
    BuildingModel,
    ProjectModel,
    RoomModel,
)


def make_project() -> ProjectModel:
    component = BuildingComponentModel(
        id=1,
        name="Außenwand Nord",
        component_type="Außenwand",
        area_m2=12.0,
        u_value_w_m2k=0.24,
        adjacent_temperature_c=-12.0,
        orientation="Nord",
        thermal_bridge_allowance_w_m2k=0.05,
    )
    room = RoomModel(
        id=1,
        floor="Erdgeschoss",
        room_number="EG-01",
        name="Wohnzimmer",
        area_m2=20.0,
        volume_m3=50.0,
        design_temperature_c=20.0,
        heating_load_w=650.0,
        components=[component],
    )
    building = BuildingModel(
        building_type="Einfamilienhaus",
        construction_year=2000,
        heated_area_m2=150.0,
        heated_volume_m3=375.0,
        outdoor_temperature_c=-12.0,
        standard_indoor_temperature_c=20.0,
        air_change_per_h=0.50,
        thermal_bridge_allowance_w_m2k=0.05,
        number_of_floors=2,
    )
    return ProjectModel(
        id=1,
        project_number="2026-001",
        customer="Testkunde",
        street="Musterstraße 1",
        postcode="75015",
        city="Bretten",
        editor="Andreas Vogt",
        building=building,
        rooms=[room],
    )


def test_complete_project_is_valid() -> None:
    project = make_project()
    assert project.is_complete
    assert project.validate() == []


def test_project_totals() -> None:
    project = make_project()
    assert project.total_room_area_m2 == 20.0
    assert project.total_room_volume_m3 == 50.0
    assert project.total_heating_load_w == 650.0


def test_incomplete_room_is_reported() -> None:
    project = make_project()
    project.rooms[0].components.clear()
    errors = project.validate()
    assert not project.is_complete
    assert "Wohnzimmer: Keine Bauteile zugeordnet." in errors
