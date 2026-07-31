# Heizlast-Engine

## Modul 1: Transmission

Das Modul `app/calculations/transmission.py` berechnet den
Transmissionswärmeverlust eines Bauteils nach:

```text
Q = A × (U + ΔU_WB) × ΔT
```

Dabei bedeuten:

- `A`: Bauteilfläche in m²
- `U`: U-Wert in W/(m²K)
- `ΔU_WB`: pauschaler Wärmebrückenzuschlag in W/(m²K)
- `ΔT`: Temperaturdifferenz zwischen Raum und angrenzendem Bereich
- `Q`: Wärmeverlust in W

Das Modul ist unabhängig von der Benutzeroberfläche und wird vollständig
durch automatisierte Tests geprüft.
