from app.services.building_service import DEFAULT_PROFILE


def test_default_building_profile() -> None:
    assert DEFAULT_PROFILE["building_type"] == "Einfamilienhaus"
    assert DEFAULT_PROFILE["standard_room_height_m"] == 2.50
    assert DEFAULT_PROFILE["air_change_per_h"] == 0.50
