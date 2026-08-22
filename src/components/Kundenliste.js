import React from "react";

import { Button, Card, Accordion} from 'react-bootstrap';
import Kunde from "./Kunde.js"
import { kundePasstFilter } from "../utils/kundenFilter.js"
import { sumZeilen, berechnePreis } from "../utils/preis.js"
import 'bootstrap/dist/css/bootstrap.min.css';



const Kundenliste = (props) => {

    let kundenListe = []
    let kundenObjekte = []

    Object.keys(props.kunden).forEach(k => {

        let kundenObj = props.kunden[k]

        if ('abos' in kundenObj) { // support databses that used old "only single day abo -> move abos to day 1"
            kundenObj.abosDay1 = kundenObj.abos;
            kundenObj.abosDay2 = 0;
            kundenObj.abosDay3 = 0;
            delete kundenObj.abos;
        }

        if (!kundePasstFilter(kundenObj, props)){
            return // same as continue
        }

        kundenObjekte.push(kundenObj)

    });

    // console.log(kundenObjekte)
    //Order Kunden
    // kundenObjekte.sort(function(a, b){
    //     console.log(a, b)
    //     return (parseInt(a.id.replace("kunde","")) - parseInt(b.id.replace("kunde","")))
    // });   

    kundenObjekte.sort((a, b) => {
        if (a.name === "") return 1;  // Push "Neuer Kunde" to the end
        if (b.name === "") return -1; // Pull other values before "Neuer Kunde"
        return a.name.localeCompare(b.name);     // Regular comparison for other values
    });
    

    // console.log(kundenObjekte)

    kundenObjekte.forEach((kundenObj) => {
        kundenListe.push(
            (<Kunde
                key = {kundenObj.id}
                id = {kundenObj.id}
                abosDay1 = {kundenObj.abosDay1 || 0}
                abosDay2 = {kundenObj.abosDay2 || 0}
                abosDay3 = {kundenObj.abosDay3 || 0}
                neusteKundenId = {props.neusteKundenId}
                name={kundenObj.name}
                viertel={kundenObj.viertel} 
                halbe={kundenObj.halbe} 
                ganze={kundenObj.ganze}
                innereien={kundenObj.innereien}
                gewicht={kundenObj.gewicht}
                notiz={kundenObj.notiz}
                zusatzBezeichnung={kundenObj.zusatzBezeichnung}
                zusatzPreis={kundenObj.zusatzPreis}
                preis={kundenObj.preis}
                abholung={kundenObj.abholung} 
                bezahlt={kundenObj.bezahlt} 
                zeilen={kundenObj.zeilen}
                customerOrderChanged={props.customerOrderChanged}
                customerZeileAdded={props.customerZeileAdded}
                customerZeilePrint={props.customerZeilePrint}
                customerZeileRemoved={props.customerZeileRemoved}
                customerBezahlt={props.customerBezahlt}
                customerChangeName={props.customerChangeName}
                customerChangeAbosDay1={props.customerChangeAbosDay1}
                customerChangeAbosDay2={props.customerChangeAbosDay2}

                customerChangeAbosDay3={props.customerChangeAbosDay3}
            
                customerDelete={props.customerDelete}
                kilopreis={props.kilopreis}
                bezErsterTag={props.bezErsterTag}
                bezZweiterTag={props.bezZweiterTag}

                selected={props.selectedKunden.includes(kundenObj.id)}
                toggleKundeSelected={props.toggleKundeSelected}
                />
            )
        )

    })

    let ausgewählteGesamtpreis = 0
    props.selectedKunden.forEach((id) => {
        const kundenObj = props.kunden[id]
        if (kundenObj){
            ausgewählteGesamtpreis += berechnePreis(sumZeilen(kundenObj.zeilen), props.kilopreis) + (parseFloat(kundenObj.zusatzPreis) || 0)
        }
    })

    return (
        <Accordion style={{"padding": "30px", "paddingTop":"120px"}}>
            {kundenListe}
            <Card>
                <Card.Header>
                    <Accordion.Toggle as={Button} variant="link" eventKey="neu" onClick={props.customerAddNew}>
                        Neuen Kunden hinzufügen
                    </Accordion.Toggle>
                </Card.Header>
            </Card>
            <div style={{"textAlign": "center", "padding":"20px"}}>
                        <Button variant="primary" onClick={props.exportCSV}>Periode als CSV exportieren</Button>{' '}
            </div>

            {props.selectedKunden.length > 0 &&
                <div style={{
                    position: "fixed", bottom: "20px", right: "20px", zIndex: 1050,
                    background: "#fff", border: "2px solid #007bff", borderRadius: "8px",
                    padding: "12px 20px", boxShadow: "0 2px 10px rgba(0,0,0,0.25)", textAlign: "center"
                }}>
                    <div>{props.selectedKunden.length} Kunde{props.selectedKunden.length > 1 ? "n" : ""} ausgewählt</div>
                    <div style={{"fontSize":"1.4em", "fontWeight":"bold"}}>{ausgewählteGesamtpreis.toFixed(2)} €</div>
                    <Button size="sm" variant="secondary" onClick={props.clearSelectedKunden} style={{"marginTop":"6px"}}>Auswahl aufheben</Button>
                </div>
            }
        </Accordion>

    )
}



const kundenübersicht = (props) => {
  return (
    <div>
        <Kundenliste {... props}/>
    </div>

  );
}

export default kundenübersicht;




