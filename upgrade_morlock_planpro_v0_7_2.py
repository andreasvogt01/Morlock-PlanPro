from __future__ import annotations

from pathlib import Path

ROOT = Path.cwd()

if not (ROOT / "start.py").exists() or not (ROOT / "app").exists():
    raise SystemExit(
        "Bitte dieses Skript im Projektordner neben start.py ausführen."
    )


def write_file(relative_path: str, content: str) -> None:
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


write_file(
    "app/calculations/room.py",
    """from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from app.calculations.transmission import (
    TransmissionResult,
    TransmissionSurface,
    calculate_total_transmission,
)
from app.calculations.ventilation import (
    VentilationInput,
    VentilationResult,
    calculate_ventilation_heat_loss,
)


@dataclass(frozen=True, slots=True)
class RoomHeatLoadInput:
    room_name: str
    area_m2: float
    volume_m3: float
    indoor_temperature_c: float
    outdoor_temperature_c: float
    air_change_per_h: float
    surfaces: tuple[TransmissionSurface, ...]
    mechanical_airflow_m3_h: float = 0.0
    heat_recovery_efficiency: float = 0.0
    minimum_air_change_per_h: float = 0.0

    def validate(self) -> None:
        if not self.room_name.strip():
            raise ValueError("Der Raumname darf nicht leer sein.")
        if self.area_m2 <= 0:
            raise ValueError("Die Raumfläche muss größer als 0 m² sein.")
        if self.volume_m3 < 0:
            raise ValueError("Das Raumvolumen darf nicht negativ sein.")


@dataclass(frozen=True, slots=True)
class RoomHeatLoadResult:
    room_name: str
    area_m2: float
    transmission_results: tuple[TransmissionResult, ...]
    ventilation_result: VentilationResult
    transmission_heat_loss_w: float
    ventilation_heat_loss_w: float
    total_heat_load_w: float
    specific_heat_load_w_m2: float


def calculate_room_heat_load(
    data: RoomHeatLoadInput,
) -> RoomHeatLoadResult:
    data.validate()

    transmission_results, transmission_total = (
        calculate_total_transmission(data.surfaces)
    )

    ventilation_result = calculate_ventilation_heat_loss(
        VentilationInput(
            room_volume_m3=data.volume_m3,
            indoor_temperature_c=data.indoor_temperature_c,
            outdoor_temperature_c=data.outdoor_temperature_c,
            air_change_per_h=data.air_change_per_h,
            mechanical_airflow_m3_h=data.mechanical_airflow_m3_h,
            heat_recovery_efficiency=data.heat_recovery_efficiency,
            minimum_air_change_per_h=data.minimum_air_change_per_h,
        )
    )

    total_heat_load = (
        transmission_total
        + ventilation_result.total_heat_loss_w
    )
    specific_heat_load = total_heat_load / data.area_m2

    return RoomHeatLoadResult(
        room_name=data.room_name,
        area_m2=data.area_m2,
        transmission_results=tuple(transmission_results),
        ventilation_result=ventilation_result,
        transmission_heat_loss_w=transmission_total,
        ventilation_heat_loss_w=(
            ventilation_result.total_heat_loss_w
        ),
        total_heat_load_w=total_heat_load,
        specific_heat_load_w_m2=specific_heat_load,
    )


def calculate_building_heat_load(
    rooms: Iterable[RoomHeatLoadInput],
) -> tuple[list[RoomHeatLoadResult], float]:
    results = [
        calculate_room_heat_load(room)
        for room in rooms
    ]
    total_heat_load_w = sum(
        result.total_heat_load_w
        for result in results
    )
    return results, total_heat_load_w
""",
)

write_file(
    "tests/test_room_heatload.py",
    """import pytest

from app.calculations.room import (
    RoomHeatLoadInput,
    calculate_building_heat_load,
    calculate_room_heat_load,
)
from app.calculations.transmission import TransmissionSurface


def make_room(
    name: str = "Wohnzimmer",
    area_m2: float = 20.0,
) -> RoomHeatLoadInput:
    return RoomHeatLoadInput(
        room_name=name,
        area_m2=area_m2,
        volume_m3=50.0,
        indoor_temperature_c=20.0,
        outdoor_temperature_c=-10.0,
        air_change_per_h=0.5,
        surfaces=(
            TransmissionSurface(
                name="Außenwand",
                area_m2=10.0,
                u_value_w_m2k=0.24,
                indoor_temperature_c=20.0,
                adjacent_temperature_c=-10.0,
            ),
            TransmissionSurface(
                name="Fenster",
                area_m2=3.0,
                u_value_w_m2k=1.0,
                indoor_temperature_c=20.0,
                adjacent_temperature_c=-10.0,
            ),
        ),
    )


def test_room_heat_load_combines_transmission_and_ventilation() -> None:
    result = calculate_room_heat_load(make_room())

    assert result.transmission_heat_loss_w == pytest.approx(162.0)
    assert result.ventilation_heat_loss_w == pytest.approx(255.0)
    assert result.total_heat_load_w == pytest.approx(417.0)
    assert result.specific_heat_load_w_m2 == pytest.approx(20.85)


def test_room_heat_load_contains_component_results() -> None:
    result = calculate_room_heat_load(make_room())

    assert len(result.transmission_results) == 2
    assert result.transmission_results[0].name == "Außenwand"
    assert result.ventilation_result.used_air_change_per_h == 0.5


def test_building_heat_load_sums_all_rooms() -> None:
    rooms = [
        make_room("Wohnzimmer", 20.0),
        make_room("Schlafzimmer", 15.0),
    ]

    results, total = calculate_building_heat_load(rooms)

    assert len(results) == 2
    assert total == pytest.approx(834.0)


@pytest.mark.parametrize(
    ("room_name", "area_m2", "volume_m3"),
    [
        ("", 20.0, 50.0),
        ("Wohnzimmer", 0.0, 50.0),
        ("Wohnzimmer", -1.0, 50.0),
        ("Wohnzimmer", 20.0, -1.0),
    ],
)
def test_invalid_room_data(
    room_name: str,
    area_m2: float,
    volume_m3: float,
) -> None:
    data = make_room(room_name or "Wohnzimmer", area_m2)
    data = RoomHeatLoadInput(
        room_name=room_name,
        area_m2=area_m2,
        volume_m3=volume_m3,
        indoor_temperature_c=data.indoor_temperature_c,
        outdoor_temperature_c=data.outdoor_temperature_c,
        air_change_per_h=data.air_change_per_h,
        surfaces=data.surfaces,
    )

    with pytest.raises(ValueError):
        calculate_room_heat_load(data)
""",
)

write_file(
    "docs/RAUMHEIZLAST_ENGINE.md",
    """# Raumheizlast-Engine

Das Modul `app/calculations/room.py` verbindet:

- Transmissionswärmeverluste
- Lüftungswärmeverluste
- Raumfläche
- spezifische Heizlast

Die Raumheizlast wird gebildet aus:

```text
Raumheizlast = Transmission + Lüftung
```

Zusätzlich wird berechnet:

```text
Spezifische Heizlast = Raumheizlast / Raumfläche
```

Das Modul kann außerdem mehrere Räume zu einer vorläufigen
Gebäudeheizlast summieren.

Die vollständige normative Einbindung nach DIN EN 12831,
einschließlich Aufheizzuschlägen, normativen Temperaturkorrekturen
und detaillierter Wärmebrückenbehandlung, folgt in weiteren Schritten.
""",
)

print("Raumheizlast-Engine v0.7.2 wurde angelegt.")
print("Jetzt ausführen:")
print("  python -m pytest")
