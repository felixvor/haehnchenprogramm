# Hähnchenprogramm

Bestellungen, Wiegen und Bondruck für den Hähnchenverkauf meiner Eltern.

| Ordner | Inhalt |
|---|---|
| [`version-2`](version-2) | aktuelle Version: ein Fenster, eine exe, läuft vom USB-Stick (Python, Svelte, SQLite) |
| [`version-1`](version-1) | alte Version (Flask, React), wird nicht mehr weiterentwickelt |

Wie man die Versionen baut, steht jeweils in der README im Ordner.
Die Tests von Version 2 vergleichen den Bon mit `version-1/server.py`, deshalb müssen beide Ordner nebeneinander liegen.

Datenbanken und Kundendaten gehören nicht ins Repo.
