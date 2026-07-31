# Raumheizlast-Engine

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
