from app.services.heatload_validation_service import (
    HeatLoadValidationService,
    RoomValidationResult,
)


def test_project_summary_counts_ready_rooms() -> None:
    results = [
        RoomValidationResult(
            room_id=1,
            room_name="Wohnzimmer",
            is_ready=True,
            messages=(),
        ),
        RoomValidationResult(
            room_id=2,
            room_name="Bad",
            is_ready=False,
            messages=("Keine Bauteile zugeordnet.",),
        ),
    ]

    ready, total = HeatLoadValidationService.get_project_summary(
        results
    )

    assert ready == 1
    assert total == 2
