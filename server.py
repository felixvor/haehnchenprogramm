from flask import Flask
from flask import request, jsonify, send_from_directory,  render_template
from flask_cors import CORS
import os, sys
import win32print
import json
import sqlite3
import shutil, hashlib, re
import socket, threading, time, webbrowser, urllib.request
from datetime import datetime

PORT = 5000
URL = "http://127.0.0.1:{}/".format(PORT)



app = Flask(__name__)

# dir of the server
# determine if application is a script file or frozen exe
if getattr(sys, 'frozen', False):
    application_path = os.path.dirname(sys.executable)
elif __file__:
    application_path = os.path.dirname(__file__)
# Alle Pfade (database/, static/) relativ zum Programmordner, egal von wo aus
# server.exe gestartet wird (Verknüpfung, Doppelklick, Konsole).
application_path = os.path.abspath(application_path)
os.chdir(application_path)
os.makedirs("database", exist_ok=True)

# static folder must exist in the dir
app._static_folder = os.path.join(application_path, "static")
print(app._static_folder)
CORS(app) # will allow cross origin access headers

@app.route("/available-periods", methods = ['GET', 'POST'])
def available_periods():
    name_list = os.listdir("./database")
    full_list = [os.path.join("./database",i) for i in name_list]
    time_sorted_list = sorted(full_list, key=os.path.getmtime)
    databases = [db.split("\\")[-1].replace(".db","") for db in time_sorted_list if ".db" in db]
    databases.reverse()
    return json.dumps(databases)

@app.route("/create-new-period", methods = ['POST'])
def new_period():
    json_data = request.json
    period_name = json_data["periodName"]

    if period_name == None or len(period_name) < 1:
        return "Bad/No period name given", 500

    databases = " ".join(os.listdir("./database"))

    if period_name in databases:
        return "Already exists", 500
    
    conn = sqlite3.connect("./database/{}.db".format(period_name))
    
    # Create table
    conn.execute('''CREATE TABLE allgemein
                (kilopreis NUMERIC, ersterTag TEXT, zweiterTag TEXT)''')
    
    conn.execute('''CREATE TABLE kunden
                (kundenid INTEGER PRIMARY KEY, jsonfile TEXT)''')
    
    c = conn.cursor()
    c.execute('INSERT INTO allgemein (kilopreis, ersterTag, zweiterTag) VALUES (?, ? ,?)',
               (10, "Erster Tag", "Zweiter Tag") )

    conn.commit()
    conn.close()
    return "New Database created!", 200


@app.route("/get-full-period", methods = ['POST'])
def get_full_period():
    json_data = request.json
    period_name = json_data["periodName"]

    if period_name == None or len(period_name) < 1:
        return "Bad/No period name given", 500

    conn = sqlite3.connect("./database/{}.db".format(period_name))
    c = conn.cursor()

    c.execute("SELECT * FROM kunden")
    kunden_rows = c.fetchall()
    
    kunden = {}
    for row in kunden_rows:
        kunde_json = json.loads(row[1])
        kunde_json["id"] = "kunde{}".format(row[0])
        kunden["kunde{}".format(row[0])] = kunde_json


    print(kunden)

    c.execute("SELECT * FROM allgemein")
    allgemein_row = c.fetchall()[0]
    print(allgemein_row)

    conn.commit()
    conn.close()

    return {"kilopreis":allgemein_row[0], "ersterTag":allgemein_row[1], "zweiterTag":allgemein_row[2], "kunden":kunden}, 200 



@app.route("/create-customer", methods = ['POST'])
def create_customer():
    json_data = request.json
    period_name = json_data["periodName"]
    new_customer = {"name": "", "ganze": 0, "halbe": 0, "viertel": 0, "innereien": 0, "abholung": 1, "notiz": "", "gewichtswunsch": {"unter3": 0, "3bis35": 0, "ueber35": 0, "egal": 0},"zusaetze": [], "bezahlt": False, "zeilen": []}
    if period_name == None or len(period_name) < 1:
        return "Bad/No period name given", 500 

    print(json.dumps(new_customer))

    conn = sqlite3.connect("./database/{}.db".format(period_name))
    c = conn.cursor()
    c.execute('INSERT INTO kunden (jsonfile) VALUES (?)',
               (json.dumps(new_customer),) )
    new_id = c.lastrowid
    conn.commit()
    conn.close()

    return json.dumps({"newID":new_id}), 200 

@app.route("/update-customer", methods = ['POST'])
def update_customer():
    json_data = request.json

    print(json_data)

    period_name = json_data["periodName"]

    if period_name == None or len(period_name) < 1:
        return "Bad/No period name given", 500 

    customer_id = json_data["customerId"]
    updated_customer = json_data["customer"]

    conn = sqlite3.connect("./database/{}.db".format(period_name))
    c = conn.cursor()

    c.execute('UPDATE kunden SET jsonfile = ? WHERE kundenID = ?',
               (json.dumps(updated_customer),customer_id) )
    conn.commit()
    conn.close()

    print(f"Updated ID {customer_id} with data")
    print(json.dumps(updated_customer, indent=2))

    return "Customer updated", 200

@app.route("/delete-customer", methods = ['POST'])
def delete_customer():
    json_data = request.json
    print(json_data)
    period_name = json_data["periodName"]
    if period_name == None or len(period_name) < 1:
        return "Bad/No period name given", 500 
    customer_id = json_data["customerId"]

    print("CUSTOMER ID DELETE ", customer_id)

    conn = sqlite3.connect("./database/{}.db".format(period_name))
    c = conn.cursor()
    c.execute('DELETE from kunden WHERE kundenID = ?',
               (customer_id,) )
    conn.commit()
    conn.close()
    return "Customer deleted", 200

@app.route("/update-settings", methods = ['POST'])
def update_period_settings():
    json_data = request.json
    print(json_data)
    period_name = json_data["periodName"]
    if period_name == None or len(period_name) < 1:
        return "Bad/No period name given", 500 
    settings = json_data["settings"]

    conn = sqlite3.connect("./database/{}.db".format(period_name))
    c = conn.cursor()

    for key, val in settings.items():
        print(key, val)
        c.execute('UPDATE allgemein SET '+key+' = ? WHERE rowid = 1',
             (val,) )

    conn.commit()
    conn.close()
    return "Settings Updated", 200


@app.route("/print", methods = ['POST'])
def to_printer():

    json_data = request.json
    print(json_data)
    
    if len(json_data["name"]) > 15:
        json_data["name"] = json_data["name"].replace(" ","\n")

    text = "\n\n\n\n\n\n\n\n Vielen Dank für Ihren Einkauf :-) \n \n \n {} \n------------------\n \n \n Gewicht: \n         {} gramm \n Preis: \n \n         {} EUR \n----------------\n \n {} \n \n".format(json_data['date'], json_data['gewicht'], format(json_data["preis"], ".2f"),  json_data['name'])
    
    printer_name = win32print.GetDefaultPrinter ()
    hPrinter = win32print.OpenPrinter (printer_name)

    if sys.version_info >= (3,):
        raw_data = bytes(text, encoding="latin-1")
    else:
        raw_data = text
    try:
        hJob = win32print.StartDocPrinter (hPrinter, 1, ("Hähnchenprogramm", None, "TEXT"))
        try:
            win32print.StartPagePrinter (hPrinter)
            win32print.WritePrinter (hPrinter, raw_data)
            win32print.EndPagePrinter (hPrinter)
        finally:
            win32print.EndDocPrinter (hPrinter)
    finally:
        win32print.ClosePrinter (hPrinter)
    
    return "Success", 200


def datei_hash(pfad):
    with open(pfad, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def sichere_datenbanken():
    """Legt beim Start eine Kopie jeder Datenbank in database/backup an, mit Datum und
    Uhrzeit im Namen (z.B. 11_2026_2026-11-29_14-05.db). Gibt es von genau diesem Stand
    schon eine Sicherung, wird keine neue angelegt."""
    backup_dir = os.path.join("database", "backup")
    os.makedirs(backup_dir, exist_ok=True)
    zeitstempel = datetime.now().strftime("%Y-%m-%d_%H-%M")
    for name in os.listdir("database"):
        if not name.endswith(".db"):
            continue
        quelle = os.path.join("database", name)
        stamm = name[:-3]
        muster = re.compile(re.escape(stamm) + r"_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}\.db$")
        inhalt = datei_hash(quelle)
        schon_gesichert = any(
            datei_hash(os.path.join(backup_dir, f)) == inhalt
            for f in os.listdir(backup_dir) if muster.match(f)
        )
        if schon_gesichert:
            continue
        ziel = "{}_{}.db".format(stamm, zeitstempel)
        shutil.copy2(quelle, os.path.join(backup_dir, ziel))
        print("Backup angelegt: database/backup/" + ziel)


@app.route('/')
def home():  # At the same home function as before
    return app.send_static_file('index.html')  # Return index.html from the static folder

@app.route('/<path:datei>')
def static_root(datei):
    # Dateien, die index.html im Wurzelverzeichnis erwartet (favicon.ico, manifest.json, Logos)
    if os.path.isfile(os.path.join(app._static_folder, datei)):
        return send_from_directory(app._static_folder, datei)
    return "Nicht gefunden", 404


def port_belegt():
    """True, wenn schon irgendein Programm Port 5000 benutzt. Windows erlaubt sonst
    stillschweigend zwei Server auf demselben Port, und der Browser landet beim falschen."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        s.bind(("127.0.0.1", PORT))
        return False
    except OSError:
        return True
    finally:
        s.close()

def hähnchenprogramm_antwortet():
    """True, wenn auf Port 5000 schon ein fertiges Hähnchenprogramm (mit Oberfläche) läuft."""
    try:
        with urllib.request.urlopen(URL, timeout=2) as antwort:
            return antwort.status == 200 and b'id="root"' in antwort.read()
    except Exception:
        return False

def browser_öffnen_sobald_bereit():
    # erst öffnen, wenn der Server wirklich antwortet (sonst zeigt der Browser eine Fehlerseite)
    for _ in range(50):
        if hähnchenprogramm_antwortet():
            break
        time.sleep(0.2)
    webbrowser.open(URL)


if __name__ == "__main__":
    mit_oberfläche = os.path.exists(os.path.join(app._static_folder, "index.html"))

    if port_belegt():
        if hähnchenprogramm_antwortet():
            print("Das Hähnchenprogramm läuft bereits - der Browser wird geöffnet.")
            webbrowser.open(URL)
            time.sleep(2)
        else:
            print()
            print("FEHLER: Port {} ist schon von einem anderen Programm belegt.".format(PORT))
            print("Läuft vielleicht noch ein anderes Fenster vom Hähnchenprogramm oder ein Entwicklungs-Server?")
            print("Bitte das andere Programm schließen und server.exe neu starten.")
            print()
            if getattr(sys, 'frozen', False):
                try:
                    input("Enter drücken zum Schließen ...")
                except EOFError:
                    pass
        sys.exit(1)

    try:
        sichere_datenbanken()
    except Exception as e:
        # ein fehlgeschlagenes Backup darf den Start nie verhindern
        print("Backup fehlgeschlagen:", e)

    # Browser nur öffnen, wenn das gebaute Frontend daneben liegt (dist\server.exe + dist\static).
    # In der Entwicklung (python server.py + npm start) läuft das Frontend auf localhost:3000.
    if mit_oberfläche:
        threading.Thread(target=browser_öffnen_sobald_bereit, daemon=True).start()
        print("Hähnchenprogramm läuft unter " + URL + "  (dieses Fenster offen lassen)")
    else:
        print("Kein gebautes Frontend gefunden -> Entwicklungsmodus, Frontend unter http://localhost:3000")
    app.run(host="127.0.0.1", port=PORT)

