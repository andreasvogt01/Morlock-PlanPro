from unittest.mock import patch

from app.services.project_model_service import ProjectModelService


PROJECT_ROW = {
    "id": 1,
    "project_number": "2026-001",
    "customer": "Testkunde",
    "street": "Musterstraße 1",
    "postcode": "75015",
    "city": "Bretten",
    "editor": "Andreas Vogt",
    "construction_year": 2000,
    "heated_area_m2": 150.0,
    "outdoor_temperature_c": -12.0,
}

BUILDING_ROW = {
    "building_type": "Einfamilienhaus",
    "heated_volume_m3": 375.0,
    "design_indoor_temperature_c": 20.0,
    "air_change_per_h": 0.50,
    "thermal_bridge_allowance": 0.05,
    "number_of_floors": 2,
    "detached": 1,
    "notes": "",
}

ROOM_ROWS = [
    {
        "id": 10,
        "floor": "Erdgeschoss",
        "room_number": "EG-01",
        "room_name": "Wohnzimmer",
        "area_m2": 20.0,
        "volume_m3": 50.0,
        "temperature_c": 20.0,
        "heating_type": "Wand-/Deckenheizung",
        "heating_load_w": 650.0,
    }
]

ASSIGNMENTS = [
    {
        "id": 100,
        "component_name": "Außenwand Nord",
        "component_type": "Außenwand",
        "area_m2": 12.0,
        "u_value": 0.24,
        "adjacent_temperature_c": None,
        "orientation": "Nord",
    }
]


@patch(
    "app.services.project_model_service."
    "ComponentService.list_room_assignments",
    return_value=ASSIGNMENTS,
)
@patch(
    "app.services.project_model_service."
    "RoomService.list_for_project",
    return_value=ROOM_ROWS,
)
@patch(
    "app.services.project_model_service."
    "BuildingService.get",
    return_value=BUILDING_ROW,
)
@patch(
    "app.services.project_model_service."
    "ProjectService.get",
    return_value=PROJECT_ROW,
)
def test_load_complete_project_model(
    project_get,
    building_get,
    rooms_get,
    assignments_get,
) -> None:
    project = ProjectModelService.load(1)

    assert project.id == 1
    assert project.project_number == "2026-001"
    assert project.building.building_type == "Einfamilienhaus"
    assert len(project.rooms) == 1
    assert project.rooms[0].name == "Wohnzimmer"
    assert len(project.rooms[0].components) == 1

    component = project.rooms[0].components[0]
    assert component.name == "Außenwand Nord"
    assert component.adjacent_temperature_c == -12.0
    assert component.thermal_bridge_allowance_w_m2k == 0.05


@patch(
    "app.services.project_model_service.ProjectService.get",
    return_value=None,
)
def test_missing_project_raises_error(project_get) -> None:
    try:
        ProjectModelService.load(999)
    except ValueError as error:
        assert str(error) == "Projekt nicht gefunden."
    else:
        raise AssertionError("ValueError wurde nicht ausgelöst.")
