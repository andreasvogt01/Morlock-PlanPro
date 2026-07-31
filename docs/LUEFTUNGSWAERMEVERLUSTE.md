# Lüftungswärmeverluste

Das Modul `app/calculations/ventilation.py` berechnet:

```text
Q = 0,34 × V̇ × ΔT
```

Berücksichtigt werden:

- natürlicher Luftwechsel über Raumvolumen und Luftwechselrate
- Mindestluftwechsel
- mechanischer Außenluftvolumenstrom
- Wärmerückgewinnungsgrad
- Innen- und Außentemperatur

Hinweis: Das Modul ist ein eigenständiger Rechenkern. Die vollständige
normative Einbindung in den DIN-EN-12831-Nachweis erfolgt in einem späteren
Schritt.
