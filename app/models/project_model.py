from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class BuildingComponentModel:
    id: int | None
    name: str
    component_type: str
    area_m2: float
    u_value_w_m2k: float
    adjacent_temperature_c: float | None
    orientation: str = ""
    thermal_bridge_allowance_w_m2k: float = 0.0

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.name.strip():
            errors.append("Bauteilbezeichnung fehlt.")
        if self.area_m2 <= 0:
            errors.append(f"{self.name or 'Bauteil'}: Fläche muss größer als 0 m² sein.")
        if self.u_value_w_m2k <= 0:
            errors.append(f"{self.name or 'Bauteil'}: U-Wert muss größer als 0 sein.")
        if self.thermal_bridge_allowance_w_m2k < 0:
            errors.append(
                f"{self.name or 'Bauteil'}: Wärmebrückenzuschlag darf nicht negativ sein."
            )
        return errors


@dataclass(slots=True)
class RoomModel:
    id: int | None
    floor: str
    room_number: str
    name: str
    area_m2: float
    volume_m3: float
    design_temperature_c: float
    heating_type: str = ""
    heating_load_w: float = 0.0
    components: list[BuildingComponentModel] = field(default_factory=list)

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.name.strip():
            errors.append("Raumbezeichnung fehlt.")
        if self.area_m2 <= 0:
            errors.append(f"{self.name or 'Raum'}: Fläche muss größer als 0 m² sein.")
        if self.volume_m3 <= 0:
            errors.append(f"{self.name or 'Raum'}: Volumen muss größer als 0 m³ sein.")
        if self.design_temperature_c <= 0:
            errors.append(
                f"{self.name or 'Raum'}: Solltemperatur muss größer als 0 °C sein."
            )
        if not self.components:
            errors.append(f"{self.name or 'Raum'}: Keine Bauteile zugeordnet.")
        for component in self.components:
            errors.extend(component.validate())
        return errors

    @property
    def is_complete(self) -> bool:
        return not self.validate()


@dataclass(slots=True)
class BuildingModel:
    building_type: str
    construction_year: int
    heated_area_m2: float
    heated_volume_m3: float
    outdoor_temperature_c: float
    standard_indoor_temperature_c: float
    air_change_per_h: float
    thermal_bridge_allowance_w_m2k: float
    number_of_floors: int
    detached: bool = True
    notes: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.building_type.strip():
            errors.append("Gebäudeart fehlt.")
        if self.construction_year < 1800:
            errors.append("Baujahr ist unplausibel.")
        if self.heated_area_m2 <= 0:
            errors.append("Beheizte Fläche muss größer als 0 m² sein.")
        if self.heated_volume_m3 < 0:
            errors.append("Beheiztes Volumen darf nicht negativ sein.")
        if self.air_change_per_h <= 0:
            errors.append("Luftwechsel muss größer als 0 1/h sein.")
        if self.thermal_bridge_allowance_w_m2k < 0:
            errors.append("Wärmebrückenzuschlag darf nicht negativ sein.")
        if self.number_of_floors <= 0:
            errors.append("Anzahl der Geschosse muss größer als 0 sein.")
        return errors


@dataclass(slots=True)
class ProjectModel:
    id: int | None
    project_number: str
    customer: str
    street: str
    postcode: str
    city: str
    editor: str
    building: BuildingModel
    rooms: list[RoomModel] = field(default_factory=list)

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.project_number.strip():
            errors.append("Projekt-Nr. fehlt.")
        if not self.customer.strip():
            errors.append("Kunde fehlt.")
        if not self.street.strip():
            errors.append("Straße fehlt.")
        if not self.postcode.isdigit() or len(self.postcode) != 5:
            errors.append("Postleitzahl muss fünfstellig sein.")
        if not self.city.strip():
            errors.append("Ort fehlt.")
        errors.extend(self.building.validate())
        if not self.rooms:
            errors.append("Dem Projekt sind keine Räume zugeordnet.")
        for room in self.rooms:
            errors.extend(room.validate())
        return errors

    @property
    def is_complete(self) -> bool:
        return not self.validate()

    @property
    def total_room_area_m2(self) -> float:
        return sum(room.area_m2 for room in self.rooms)

    @property
    def total_room_volume_m3(self) -> float:
        return sum(room.volume_m3 for room in self.rooms)

    @property
    def total_heating_load_w(self) -> float:
        return sum(room.heating_load_w for room in self.rooms)
