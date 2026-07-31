# Entwicklungsablauf

## Neue Funktion beginnen

```powershell
git checkout -b feature/name-der-funktion
```

## Tests ausfÃ¼hren

```powershell
python -m pytest
```

## Ã„nderungen sichern

```powershell
git add .
git commit -m "Beschreibung der Ã„nderung"
git push -u origin feature/name-der-funktion
```

## Laufzeitdateien

- Protokoll: `logs/morlock_planpro.log`
- Datenbank: `data/morlock_planpro.sqlite3`
- Sicherungen: `backups/`