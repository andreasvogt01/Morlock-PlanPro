# Morlock PlanPro v0.4.0

Neu in diesem Release:

- Firmeneinstellungen in SQLite
- Morlock-Firmendaten vorbelegt
- Logoauswahl mit Vorschau
- neues Morlock-Logo enthalten
- erste echte Kundenmappe als PDF
- Projekt- und Raumdaten werden in die PDF übernommen

## Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python .\start.py
```

## Test

1. Projekt anlegen oder öffnen
2. Räume erfassen
3. Firmeneinstellungen öffnen und prüfen
4. Kundenmappe erstellen
5. PDF im Ordner `exports` öffnen
