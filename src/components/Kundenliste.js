import React from "react";

import { Button, Card, Accordion} from 'react-bootstrap';
import Kunde from "./Kunde.js"
import { kundePasstFilter } from "../utils/kundenFilter.js"
import { gesamtPreis, formatEuro } from "../utils/preis.js"
import 'bootstrap/dist/css/bootstrap.min.css';



const Kundenliste = (props) => {

    const kundenObjekte = Object.values(props.kunden).filter(kundenObj => kundePasstFilter(kundenObj, props))

    kundenObjekte.sort((a, b) => {
        if (a.name === "") return 1;  // neue Kunden ohne Namen ans Ende
        if (b.name === "") return -1;
        return a.name.localeCompare(b.name);
    });

    const kundenListe = kundenObjekte.map((kundenObj) => (
        <Kunde
            // Periode im key: beim Periodenwechsel werden die Eingabefelder neu
            // aufgebaut, statt die Werte des gleichnamigen Kunden der alten Periode zu zeigen.
            key = {props.aktivePeriode + "_" + kundenObj.id}
            id = {kundenObj.id}
            neusteKundenId = {props.neusteKundenId}
            name={kundenObj.name}
            viertel={kundenObj.viertel}
            halbe={kundenObj.halbe}
            ganze={kundenObj.ganze}
            innereien={kundenObj.innereien}
            notiz={kundenObj.notiz}
            gewichtswunsch={kundenObj.gewichtswunsch}
            zusaetze={kundenObj.zusaetze}
            abholung={kundenObj.abholung}
            bezahlt={kundenObj.bezahlt}
            zeilen={kundenObj.zeilen}
            customerOrderChanged={props.customerOrderChanged}
            customerZeileAdded={props.customerZeileAdded}
            customerZeilePrint={props.customerZeilePrint}
            customerZeileRemoved={props.customerZeileRemoved}
            customerBezahlt={props.customerBezahlt}
            customerChangeName={props.customerChangeName}
            customerDelete={props.customerDelete}
            zeigeMeldung={props.zeigeMeldung}
            kilopreis={props.kilopreis}
            bezErsterTag={props.bezErsterTag}
            bezZweiterTag={props.bezZweiterTag}

            selected={props.selectedKunden.includes(kundenObj.id)}
            toggleKundeSelected={props.toggleKundeSelected}
        />
    ))

    let ausgewählteGesamtpreis = 0
    props.selectedKunden.forEach((id) => {
        const kundenObj = props.kunden[id]
        if (kundenObj){
            ausgewählteGesamtpreis += gesamtPreis(kundenObj, props.kilopreis)
        }
    })

    return (
        <Accordion style={{"padding": "30px", "paddingTop":"90px"}}>
            {kundenListe}
            <Card>
                <Card.Header>
                    <Accordion.Toggle as={Button} variant="link" eventKey="neu" onClick={props.customerAddNew}>
                        + Neuen Kunden hinzufügen
                    </Accordion.Toggle>
                </Card.Header>
            </Card>
            <div style={{"textAlign": "center", "padding":"20px"}}>
                <Button variant="outline-primary" onClick={props.exportCSV}>Periode als CSV exportieren</Button>
            </div>

            {props.selectedKunden.length > 0 &&
                <div style={{
                    position: "fixed", bottom: "20px", right: "20px", zIndex: 1050,
                    background: "#fff", border: "2px solid #007bff", borderRadius: "8px",
                    padding: "12px 20px", boxShadow: "0 2px 10px rgba(0,0,0,0.25)", textAlign: "center"
                }}>
                    <div>{props.selectedKunden.length} Kunde{props.selectedKunden.length > 1 ? "n" : ""} ausgewählt</div>
                    <div style={{"fontSize":"1.4em", "fontWeight":"bold"}}>{formatEuro(ausgewählteGesamtpreis)}</div>
                    <Button size="sm" variant="secondary" onClick={props.clearSelectedKunden} style={{"marginTop":"6px"}}>Auswahl aufheben</Button>
                </div>
            }
        </Accordion>
    )
}

export default Kundenliste;
