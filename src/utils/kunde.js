// Gewichtswunsch (wie im Bestellformular): pro Klasse wird eingetragen,
// wie viele Hähnchen der Kunde in dieser Klasse möchte.
export const GEWICHTSKLASSEN = [
    { key: "unter3", label: "< 3 kg" },
    { key: "3bis35", label: "3 – 3,5 kg" },
    { key: "ueber35", label: "> 3,5 kg" },
    { key: "egal", label: "Egal" },
]

export const leererGewichtswunsch = () =>
    Object.fromEntries(GEWICHTSKLASSEN.map(k => [k.key, 0]))

export const sumGewichtswunsch = (gewichtswunsch) =>
    GEWICHTSKLASSEN.reduce((s, k) => s + ((gewichtswunsch || {})[k.key] || 0), 0)

// {unter3: 4, ueber35: 7, egal: 2} -> "4× < 3 kg, 7× > 3,5 kg, 2× Egal"
export const gewichtswunschText = (gewichtswunsch) =>
    GEWICHTSKLASSEN
        .filter(k => ((gewichtswunsch || {})[k.key] || 0) > 0)
        .map(k => gewichtswunsch[k.key] + "× " + k.label)
        .join(", ")

// Bringt Kunden aus älteren Datenbanken auf das aktuelle Format, damit der
// Rest des Programms sich nicht um alte Felder kümmern muss. Die alten Felder
// werden entfernt und beim nächsten Speichern des Kunden nicht mehr geschrieben.
export const normalisiereKunde = (kundenObj) => {
    const k = { ...kundenObj }

    // Abos werden nicht mehr gepflegt
    delete k.abos
    delete k.abosDay1
    delete k.abosDay2
    delete k.abosDay3

    // alter einzelner Zusatz -> Liste von Zusätzen
    if (!Array.isArray(k.zusaetze)) {
        k.zusaetze = []
        const preis = parseFloat(k.zusatzPreis) || 0
        if ((k.zusatzBezeichnung && k.zusatzBezeichnung.trim() !== "") || preis !== 0) {
            k.zusaetze.push({ bezeichnung: k.zusatzBezeichnung || "", preis })
        }
    }
    delete k.zusatzBezeichnung
    delete k.zusatzPreis

    // Server hat früher neue Kunden mit abholung 0 angelegt
    if (k.abholung !== 1 && k.abholung !== 2) k.abholung = 1

    // Gewichtswunsch: Anzahl pro Klasse (kurzzeitig gab es eine Liste ohne Anzahl -> verwerfen)
    const wunsch = leererGewichtswunsch()
    if (k.gewichtswunsch && typeof k.gewichtswunsch === "object" && !Array.isArray(k.gewichtswunsch)) {
        for (const key of Object.keys(wunsch)) {
            wunsch[key] = Math.max(0, parseInt(k.gewichtswunsch[key]) || 0)
        }
    }
    k.gewichtswunsch = wunsch

    for (const feld of ["ganze", "halbe", "viertel", "innereien"]) {
        k[feld] = parseFloat(k[feld]) || 0
    }
    if (!Array.isArray(k.zeilen)) k.zeilen = []
    if (typeof k.notiz !== "string") k.notiz = ""
    if (typeof k.name !== "string") k.name = ""

    return k
}
