# ProjectModelService v0.8.1

Der Service lädt ein vollständiges Projekt aus SQLite und erzeugt daraus:

- ProjectModel
- BuildingModel
- RoomModel
- BuildingComponentModel

Datenquellen:

- ProjectService
- BuildingService
- RoomService
- ComponentService

Fehlende angrenzende Temperaturen werden mit der
Normaußentemperatur des Projekts ergänzt.
