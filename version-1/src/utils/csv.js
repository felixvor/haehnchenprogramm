// Helfer für den CSV-Export: Separator ";" (deutsches Excel-Format),
// Komma als Dezimaltrennzeichen, Escaping von Freitext-Feldern (Name, Notiz).

export const csvEscape = (value) => {
    const str = String(value === undefined || value === null ? "" : value)
    if (/[;"\n\r]/.test(str)) {
        return '"' + str.replace(/"/g, '""') + '"'
    }
    return str
}

export const csvZahl = (num) => Number(num).toFixed(2).replace(".", ",")

// Löst den Download über einen Blob mit UTF-8-BOM aus, damit Excel unter
// Windows Umlaute (ä/ö/ü/ß) korrekt anzeigt statt sie kaputt zu interpretieren.
export const downloadCSV = (csvContent, dateiname) => {
    const BOM = "﻿"
    const blob = new Blob([BOM + csvContent], { type: "text/csv;charset=utf-8;" })
    const url = URL.createObjectURL(blob)
    const element = document.createElement('a')
    element.setAttribute('href', url)
    element.setAttribute('download', dateiname)
    element.style.display = 'none'
    document.body.appendChild(element)
    element.click()
    document.body.removeChild(element)
    URL.revokeObjectURL(url)
}
