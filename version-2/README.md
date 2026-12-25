# Hähnchenprogramm, Version 2

Bestellungen, Wiegen und Bondruck für den Hähnchenverkauf. Ein Fenster, keine Konsole, kein Server.

## Benutzen

Das fertige Programm liegt im Ordner `version-2` neben `entwicklung`. Dessen Inhalt auf den USB-Stick kopieren und `Hähnchenprogramm.exe` doppelklicken.

- `Hähnchenprogramm.exe`: das Programm
- `daten\haehnchen.db`: alle Perioden, Bestellungen und der Kundenstamm
- `daten\sicherungen`: automatische Kopien beim Start und beim Schließen (die letzten 60)
- `daten\fehler.log`: entsteht nur, wenn etwas schiefgeht

Bei einem Update nur die exe ersetzen, den Ordner `daten` behalten.
Nötig ist Microsoft Edge WebView2. In Windows 11 ist es enthalten.

## Entwickeln

    powershell -ExecutionPolicy Bypass -File build.ps1

baut Oberfläche und exe, lässt die Tests laufen und legt die exe in den Ordner `version-2` neben `entwicklung`. Dazu braucht es Python 3.12 und Node.js.

| Ort | Inhalt |
|---|---|
| `haehnchen/start.py` | Fenster öffnen und schließen |
| `haehnchen/api.py` | alles, was die Oberfläche aufrufen kann |
| `haehnchen/datenbank.py` | Schema, Migrationen, Abfragen |
| `haehnchen/bon.py` | Bontext und Druck, aus Version 1 übernommen |
| `haehnchen/preis.py` | die einzige Stelle, die Preise ausrechnet |
| `haehnchen/v1_import.py` | alte Datenbanken einlesen (nur lesend) |
| `ui/src` | Oberfläche in Svelte |
| `tests` | Tests, der Drucker ist dabei immer ersetzt |

`tests/exe_probe.py` läuft nicht automatisch mit: Es öffnet die fertige exe sichtbar auf dem Bildschirm.

Gut zu wissen:

- Ein Eintrag bei „Halbiert“ oder „Geviertelt“ ist ein ganzes Hähnchen, nur zerlegt.
- Der Bon muss Zeichen für Zeichen wie in Version 1 bleiben. `tests/test_bon.py` prüft das gegen `entwicklung/version-1/server.py`.
- Änderungen am Schema nur durch einen neuen Eintrag am Ende von `MIGRATIONEN`.
- Gelöschtes bleibt 30 Tage in der Datenbank und wird dann endgültig entfernt.
