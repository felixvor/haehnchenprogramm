import React, { useState } from "react";

import {Row, Col, Button, Modal, ToggleButtonGroup, ToggleButton} from 'react-bootstrap';
import 'bootstrap/dist/css/bootstrap.min.css';
import { kundePasstFilter } from "../utils/kundenFilter.js"
import { sumZeilen, berechnePreis } from "../utils/preis.js"

const Zusammenfassung = (props) => {

    // Eigener Bezahlt-Toggle für die Zusammenfassung, unabhängig vom
    // "Bezahlt"-Filter der Kundenliste/Navbar. "alle" ist Standard, damit
    // man beim Öffnen immer erstmal die komplette Übersicht sieht.
    const [bezahltAnzeige, setBezahltAnzeige] = useState("alle") // "bezahlt" | "unbezahlt" | "alle"

    let ganze = 0
    let halbe = 0
    let viertel = 0
    let innereien = 0
    let gewicht = 0
    let numGewogen = 0
    let numKunden = 0
    let numAbosDay1 = 0
    let numAbosDay2 = 0
    let numAbosDay3 = 0

    let bezahlt_ganze = 0
    let bezahlt_halbe = 0
    let bezahlt_viertel = 0
    let bezahlt_innereien = 0
    let bezahlt_gewicht = 0
    let bezahlt_numGewogen = 0
    let bezahlt_numKunden = 0

    Object.keys(props.kunden).forEach(k => {
        const kundenObj = props.kunden[k]

        // Suche/Tag-Filter werden weiterhin übernommen (wie in der Kundenliste),
        // der Bezahlt-Status wird hier bewusst NICHT gefiltert, sondern unten
        // über den lokalen Toggle ausgewählt.
        if (!kundePasstFilter(kundenObj, {sucheingabe: props.sucheingabe, tagesFilter: props.tagesFilter, bezahltFilter: 0})){
            return // same as continue
        }

        numKunden = numKunden + 1
        ganze = ganze + kundenObj.ganze
        halbe = halbe + kundenObj.halbe
        viertel = viertel + kundenObj.viertel
        innereien = innereien + kundenObj.innereien
        numAbosDay1 = numAbosDay1 + kundenObj.abosDay1
        numAbosDay2 = numAbosDay2 + kundenObj.abosDay2
        numAbosDay3 = numAbosDay3 + kundenObj.abosDay3

        const kundengewicht = sumZeilen(kundenObj.zeilen)
        const kundenzeilen = kundenObj.zeilen.length
        gewicht = gewicht + kundengewicht
        numGewogen = numGewogen + kundenzeilen

        if (kundenObj.bezahlt) {
            bezahlt_numKunden = bezahlt_numKunden + 1
            bezahlt_ganze = bezahlt_ganze + kundenObj.ganze
            bezahlt_halbe = bezahlt_halbe + kundenObj.halbe
            bezahlt_viertel = bezahlt_viertel + kundenObj.viertel
            bezahlt_innereien = bezahlt_innereien + kundenObj.innereien
            bezahlt_gewicht = bezahlt_gewicht + kundengewicht
            bezahlt_numGewogen = bezahlt_numGewogen + kundenzeilen
        }
    })

    // Je nach Toggle-Auswahl die passende Teilmenge für die Zahlen unten wählen.
    let angezeigt
    let anzeigeLabel
    if (bezahltAnzeige === "bezahlt") {
        angezeigt = {ganze: bezahlt_ganze, halbe: bezahlt_halbe, viertel: bezahlt_viertel, innereien: bezahlt_innereien, gewicht: bezahlt_gewicht, numGewogen: bezahlt_numGewogen}
        anzeigeLabel = "Bezahlt"
    } else if (bezahltAnzeige === "unbezahlt") {
        angezeigt = {
            ganze: ganze - bezahlt_ganze,
            halbe: halbe - bezahlt_halbe,
            viertel: viertel - bezahlt_viertel,
            innereien: innereien - bezahlt_innereien,
            gewicht: gewicht - bezahlt_gewicht,
            numGewogen: numGewogen - bezahlt_numGewogen,
        }
        anzeigeLabel = "Nicht bezahlt"
    } else {
        angezeigt = {ganze, halbe, viertel, innereien, gewicht, numGewogen}
        anzeigeLabel = "Alle"
    }

    // Durchschnittsgewicht pro Wiegung (vorher fälschlich durch Bestellanzahl
    // geteilt, dazu ohne Schutz vor Division durch 0).
    const durchschnittsgewicht = angezeigt.numGewogen > 0 ? (angezeigt.gewicht / 1000 / angezeigt.numGewogen) : null
    const umsatz = berechnePreis(angezeigt.gewicht, props.kilopreis)

    return (
            <Modal show={props.showZsmfassung} onHide={props.zusammenfassungToggle} size="lg">
                <Modal.Header closeButton>
                    <Modal.Title>Zusammenfassung</Modal.Title>
                    </Modal.Header>
                    <Modal.Body>
                        <div>
                            <Row style={{"marginBottom":"25px"}}>
                                <Col>
                                    <ToggleButtonGroup type="radio" name="bezahltAnzeige" value={bezahltAnzeige} onChange={setBezahltAnzeige}>
                                        <ToggleButton variant="outline-success" value="bezahlt">Bezahlt</ToggleButton>
                                        <ToggleButton variant="outline-danger" value="unbezahlt">Nicht bezahlt</ToggleButton>
                                        <ToggleButton variant="outline-primary" value="alle">Alle einrechnen</ToggleButton>
                                    </ToggleButtonGroup>
                                </Col>
                            </Row>

                            <Row>
                                <Col>
                                    <h4> {angezeigt.ganze + angezeigt.halbe + angezeigt.viertel} bestellte Hähnchen <small>({anzeigeLabel})</small></h4>
                                </Col>
                            </Row>
                            <Row>
                                <Col>
                                    <h4> Abos: {parseInt(numAbosDay1)} | {parseInt(numAbosDay2)} | {parseInt(numAbosDay3)}</h4>
                                </Col>
                            </Row>
                            <Row>
                                <Col sm={1}/>
                                <Col>
                                    <h5>• {angezeigt.ganze} ganz</h5>
                                </Col>
                            </Row>
                            <Row>
                                <Col sm={1}/>
                                <Col>
                                    <h5>• {angezeigt.halbe} halbiert</h5>
                                </Col>
                            </Row>
                            <Row>
                                <Col sm={1}/>
                                <Col>
                                    <h5>• {angezeigt.viertel} geviertelt</h5>
                                </Col>
                            </Row>
                            <Row>
                                <Col sm={1}/>
                                <Col>
                                    <h5>• {angezeigt.innereien} Innereien</h5>
                                </Col>
                            </Row>

                            <Row style={{"paddingTop":"35px"}}>
                                <Col>
                                    <h4> {numKunden} Kunden gesamt ( {bezahlt_numKunden}✓  {numKunden - bezahlt_numKunden}✗ )</h4>
                                </Col>
                            </Row>

                            <Row style={{"paddingTop":"35px"}}>
                                <Col>
                                    <h4>{(angezeigt.gewicht / 1000).toFixed(2)}kg abgewogen ({angezeigt.numGewogen} Wiegungen) <small>({anzeigeLabel})</small></h4>
                                    <h4>{durchschnittsgewicht !== null ? durchschnittsgewicht.toFixed(2) + "kg" : "–"} Durchschnittsgewicht pro Wiegung</h4>
                                </Col>
                            </Row>

                            <Row style={{"paddingTop":"15px"}}>
                                <Col>
                                    <h5>Umsatz ({anzeigeLabel}): {umsatz.toFixed(2)}€</h5>
                                </Col>
                            </Row>
                        </div>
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
