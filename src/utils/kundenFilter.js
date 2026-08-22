// Zentrale Filterlogik für die Kundenliste, damit Kundenliste.js und
// Zusammenfassung.js nicht mehr zwei unabhängige Kopien pflegen müssen.
// bezahltFilter: 0 = alle, 1 = nur bezahlt, 2 = nur nicht bezahlt

export const kundePasstFilter = (kundenObj, { sucheingabe, tagesFilter, bezahltFilter }) => {
    if (sucheingabe && !kundenObj.name.toLowerCase().includes(sucheingabe.toLowerCase())) {
        return false
    }

    if (tagesFilter !== 0 && kundenObj.abholung !== tagesFilter) {
        return false
    }

    if (bezahltFilter !== 0) {
        const bezahltInt = kundenObj.bezahlt ? 1 : 2
        if (bezahltInt !== bezahltFilter) {
            return false
        }
    }

    return true
}
