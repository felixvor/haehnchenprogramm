import React, { useState } from "react";

import {Row, Col, Button, Modal, ToggleButtonGroup, ToggleButton, Table} from 'react-bootstrap';
import 'bootstrap/dist/css/bootstrap.min.css';
import { kundePasstFilter } from "../utils/kundenFilter.js"
import { sumZeilen, berechnePreis, sumZusaetze, formatEuro } from "../utils/preis.js"
import { GEWICHTSKLASSEN, leererGewichtswunsch, sumGewichtswunsch } from "../utils/kunde.js"

const leereSumme = () => ({
    ganze: 0, halbe: 0, viertel: 0, innereien: 0, gewicht: 0, numGewogen: 0, numKunden: 0, zusaetze: 0,
    wunsch: leererGewichtswunsch(), // Hähnchen je Gewichtsklasse
    ohneWunsch: 0, // bestellte Hähnchen, für die (noch) kein Gewichtswunsch eingetragen ist
})

const addiere = (summe, kundenObj) => {
    const anzahl = kundenObj.ganze + kundenObj.halbe + kundenObj.viertel
    summe.numKunden += 1
    summe.ganze += kundenObj.ganze
    summe.halbe += kundenObj.halbe
    summe.viertel += kundenObj.viertel
    summe.innereien += kundenObj.innereien
    summe.gewicht += sumZeilen(kundenObj.zeilen)
    summe.numGewogen += kundenObj.zeilen.length
    summe.zusaetze += sumZusaetze(kundenObj.zusaetze)

    const wunsch = kundenObj.gewichtswunsch || {}
    GEWICHTSKLASSEN.forEach(k => { summe.wunsch[k.key] += wunsch[k.key] || 0 })
    summe.ohneWunsch += Math.max(0, anzahl - sumGewichtswunsch(wunsch))
}

const Zusammenfassung = (props) => {

    // Eigener Bezahlt-Toggle für die Zusammenfassung, unabhängig vom
    // "Bezahlt"-Filter der Kundenliste/Navbar. "alle" ist Standard, damit
    // man beim Öffnen immer erstmal die komplette Übersicht sieht.
    const [bezahltAnzeige, setBezahltAnzeige] = useState("alle") // "bezahlt" | "unbezahlt" | "alle"

    const summen = { alle: leereSumme(), bezahlt: leereSumme(), unbezahlt: leereSumme() }

    Object.values(props.kunden).forEach(kundenObj => {
        // Suche/Tag-Filter werden weiterhin übernommen (wie in der Kundenliste),
        // der Bezahlt-Status wird hier bewusst NICHT gefiltert, sondern über den lokalen Toggle ausgewählt.
        if (!kundePasstFilter(kundenObj, {sucheingabe: props.sucheingabe, tagesFilter: props.tagesFilter, bezahltFilter: 0})){
            return
        }
        addiere(summen.alle, kundenObj)
        addiere(kundenObj.bezahlt ? summen.bezahlt : summen.unbezahlt, kundenObj)
    })

    const angezeigt = summen[bezahltAnzeige]
    const anzeigeLabel = {alle: "Alle", bezahlt: "Bezahlt", unbezahlt: "Nicht bezahlt"}[bezahltAnzeige]

    const durchschnittsgewicht = angezeigt.numGewogen > 0 ? (angezeigt.gewicht / 1000 / angezeigt.numGewogen) : null
    const umsatzHaehnchen = berechnePreis(angezeigt.gewicht, props.kilopreis)

    const zeile = (text, wert, fett) => (
        <tr>
            <td>{text}</td>
            <td className="text-right">{fett ? <b>{wert}</b> : wert}</td>
        </tr>
    )

    return (
        <Modal show={props.showZsmfassung} onHide={props.zusammenfassungToggle} size="lg">
            <Modal.Header closeButton>
                <Modal.Title>Zusammenfassung</Modal.Title>
            </Modal.Header>
            <Modal.Body>
                <div className="mb-3">
                    <ToggleButtonGroup type="radio" name="bezahltAnzeige" value={bezahltAnzeige} onChange={setBezahltAnzeige}>
                        <ToggleButton variant="outline-success" value="bezahlt">Bezahlt</ToggleButton>
                        <ToggleButton variant="outline-danger" value="unbezahlt">Nicht bezahlt</ToggleButton>
                        <ToggleButton variant="outline-primary" value="alle">Alle einrechnen</ToggleButton>
                    </ToggleButtonGroup>
                </div>

                <h4 className="mb-3">
                    {summen.alle.numKunden} Kunden <small className="text-muted">({summen.bezahlt.numKunden} ✓ bezahlt, {summen.unbezahlt.numKunden} ✗ offen)</small>
                </h4>

                <Row>
                    <Col md={6}>
                        <h5>Bestellt <small className="text-muted">({anzeigeLabel})</small></h5>
                        <Table size="sm">
                            <tbody>
                                {zeile("Hähnchen gesamt", angezeigt.ganze + angezeigt.halbe + angezeigt.viertel, true)}
                                {zeile("• ganz", angezeigt.ganze)}
                                {zeile("• halbiert", angezeigt.halbe)}
                                {zeile("• geviertelt", angezeigt.viertel)}
                                {zeile("Innereien", angezeigt.innereien)}
                            </tbody>
                        </Table>
                    </Col>
                    <Col md={6}>
                        <h5>Gewichtswünsche <small className="text-muted">(Hähnchen)</small></h5>
                        <Table size="sm">
                            <tbody>
                                {GEWICHTSKLASSEN.map(k => (
                                    <React.Fragment key={k.key}>{zeile(k.label, angezeigt.wunsch[k.key])}</React.Fragment>
                                ))}
                                {angezeigt.ohneWunsch > 0 && zeile(<span className="text-muted">ohne Angabe</span>, angezeigt.ohneWunsch)}
                            </tbody>
                        </Table>
                    </Col>
                </Row>

                <Row className="mt-2">
                    <Col md={6}>
                        <h5>Abgewogen <small className="text-muted">({anzeigeLabel})</small></h5>
                        <Table size="sm">
                            <tbody>
                                {zeile("Gewicht", (angezeigt.gewicht / 1000).toLocaleString('de-DE', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + " kg")}
                                {zeile("Wiegungen", angezeigt.numGewogen)}
                                {zeile("Ø pro Wiegung", durchschnittsgewicht !== null ? durchschnittsgewicht.toLocaleString('de-DE', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + " kg" : "–")}
                            </tbody>
                        </Table>
                    </Col>
                    <Col md={6}>
                        <h5>Umsatz <small className="text-muted">({anzeigeLabel})</small></h5>
                        <Table size="sm">
                            <tbody>
                                {zeile("Hähnchen", formatEuro(umsatzHaehnchen))}
                                {zeile("Zusätze", formatEuro(angezeigt.zusaetze))}
                                {zeile("Gesamt", formatEuro(umsatzHaehnchen + angezeigt.zusaetze), true)}
                            </tbody>
                        </Table>
                    </Col>
                </Row>
            </Modal.Body>
            <Modal.Footer>
                <Button onClick={props.zusammenfassungToggle}>
                    Ok, Danke
                </Button>
            </Modal.Footer>
        </Modal>
    );
}

export default Zusammenfassung
