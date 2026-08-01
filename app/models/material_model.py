from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class MaterialCategory(str, Enum):
    MASONRY = "Mauerwerk"
    CONCRETE = "Beton"
    INSULATION = "Dämmstoff"
    PLASTER = "Putz"
    WOOD = "Holz"
    BOARD = "Plattenwerkstoff"
    SCREED = "Estrich"
    OTHER = "Sonstiges"


@dataclass(frozen=True, slots=True)
class MaterialModel:
    id: int | None
    name: str
    category: MaterialCategory
    thermal_conductivity_w_mk: float
    density_kg_m3: float | None = None
    specific_heat_capacity_j_kgk: float | None = None
    manufacturer: str = ""
    product_name: str = ""
    notes: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []

        if not self.name.strip():
            errors.append("Materialbezeichnung fehlt.")

        if self.thermal_conductivity_w_mk <= 0:
            errors.append(
                "Die Wärmeleitfähigkeit muss größer als 0 W/(mK) sein."
            )

        if (
            self.density_kg_m3 is not None
            and self.density_kg_m3 <= 0
        ):
            errors.append(
                "Die Rohdichte muss größer als 0 kg/m³ sein."
            )

        if (
            self.specific_heat_capacity_j_kgk is not None
            and self.specific_heat_capacity_j_kgk <= 0
        ):
            errors.append(
                "Die spezifische Wärmekapazität muss größer als 0 J/(kgK) sein."
            )

        return errors

    @property
    def is_valid(self) -> bool:
        return not self.validate()

    @property
    def display_name(self) -> str:
        if self.manufacturer and self.product_name:
            return f"{self.manufacturer} {self.product_name}"
        if self.product_name:
            return self.product_name
        return self.name
