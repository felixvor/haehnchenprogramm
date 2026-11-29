import React, {useState, useEffect} from "react";
import chicken_full from "../assets/chicken_full.png"
import chicken_half from "../assets/chicken_half.png"
import chicken_quart from "../assets/chicken_quart.png"
import paid from "../assets/paid.png"
import unpaid from "../assets/unpaid.png"
import simulateMouseClick from "../utils/EventSimulator.js"
import { sumZeilen, berechnePreis, sumZusaetze, parseBetrag, formatEuro } from "../utils/preis.js"
import { GEWICHTSKLASSEN, sumGewichtswunsch } from "../utils/kunde.js"
import { Row, Col, Button, Card, Accordion, Table, Form, FormControl, Modal, InputGroup} from 'react-bootstrap';


// Enter in einem Eingabefeld = Feld verlassen. Das onBlur speichert dann.
const blurOnEnter = (e) => {
    if (e.key === 'Enter') {
        e.preventDefault()
        e.target.blur()
    }
}


// Zahlenfeld mit kleinen − / + Knöpfen. Tippen geht weiterhin.
// onSpeichern(n): n = neuer Wert nach Klick auf −/+, undefined nach Verlassen des Feldes.
const ZahlFeld = ({wert, setWert, onSpeichern, schritt = 1, breite = 46, label}) => {
    const zahl = parseFloat(String(wert).replace(",", ".")) || 0
    const ändern = (delta) => {
        const neu = Math.max(0, Math.round((zahl + delta) * 100) / 100)
        setWert(String(neu))
        onSpeichern(neu)
    }
    return (
        <InputGroup className="zahl-feld">
            <InputGroup.Prepend>
                <Button variant="light" className="zahl-btn" tabIndex={-1} disabled={zahl <= 0}
                    onClick={() => ändern(-schritt)} aria-label={label + " weniger"}>−</Button>
            </InputGroup.Prepend>
            <FormControl type="number" min="0" placeholder="0" className="text-center" style={{"width": breite + "px"}}
                value={wert}
                onChange={e => setWert(e.target.value)}
                onBlur={() => onSpeichern()}
                onKeyDown={blurOnEnter}
                aria-label={label}
                title={label}
            />
            <InputGroup.Append>
                <Button variant="light" className="zahl-btn" tabIndex={-1}
                    onClick={() => ändern(schritt)} aria-label={label + " mehr"}>+</Button>
            </InputGroup.Append>
        </InputGroup>
    )
}


// Components:

const Kundeninfo = (props) => {

    const [name, setName] = useState(props.name);

    const saveCustomerName = () => {
        if (name !== props.name) {
            props.customerChangeName(props.id, name)
        }
    }

    return (
        <Form.Row className="align-items-center">
            <Col xs={12} md="auto" className="mb-2">
                <InputGroup style={{"width":"320px"}}>
                    <InputGroup.Prepend>
                        <InputGroup.Text>Name</InputGroup.Text>
                    </InputGroup.Prepend>
                    <FormControl
                        value={name}
                        placeholder="Max Mustermann"
                        onChange={e => setName(e.target.value)}
                        onBlur={saveCustomerName}
                        onKeyDown={blurOnEnter}
                        id={"nameInput_"+props.id}
                    />
                </InputGroup>
            </Col>

            <Col xs="auto" className="mb-2 ml-md-3">
                <Gewichtswunsch {...props}/>
            </Col>

            <Col xs="auto" className="mb-2 ml-auto">
                <Button
                    size="lg"
                    style={{"minWidth":"190px"}}
                    variant={props.bezahlt ? "success" : "outline-danger"}
                    title="Klicken zum Umschalten"
                    onClick={() => props.customerBezahlt(props.id, !props.bezahlt)}
                >
                    {props.bezahlt ? "✓ Bezahlt" : "✗ Nicht bezahlt"}
                </Button>
            </Col>
        </Form.Row>
    )
}


const Bestellung = (props) => {

    const [ganze, setGanze] = useState(props.ganze);
    const [halbe, setHalbe] = useState(props.halbe);
    const [viertel, setViertel] = useState(props.viertel);
    const [innereien, setInnereien] = useState(props.innereien);
    const [abholung, setAbholung] = useState(props.abholung);
    const [notiz, setNotiz] = useState(props.notiz || "");

    // überschreibungen: Werte, die gerade erst gesetzt wurden und noch nicht im State sind
    const speichern = (überschreibungen = {}) => {
        const werte = {
            "ganze": parseInt(ganze === "" ? 0 : ganze),
            "halbe": parseFloat(halbe === "" ? 0 : halbe),
            "viertel": parseFloat(viertel === "" ? 0 : viertel),
            "innereien": parseInt(innereien === "" ? 0 : innereien),
            "abholung": abholung,
            "notiz": notiz,
            ...überschreibungen,
        }

        for (const feld of ["ganze", "halbe", "viertel", "innereien"]) {
            if (isNaN(werte[feld])) {
                props.zeigeMeldung("Bestellung nicht gespeichert: Bitte nur Zahlen eintragen.")
                return
            }
        }

        props.customerOrderChanged(props.id, werte)
    }

    const abholungGeändert = (e) => {
        const neu = e.target.value === "2" ? 2 : 1
        setAbholung(neu)
        speichern({"abholung": neu})
    }

    // −/+ speichert sofort mit dem neuen Wert, Verlassen des Feldes speichert den getippten Wert
    const speichernFeld = (feld) => (n) => speichern(n === undefined ? {} : {[feld]: n})

    const anzahlFeld = (feld, wert, setter, bild, alt) => (
        <div className="d-flex align-items-center mr-3">
            <ZahlFeld wert={wert} setWert={setter} onSpeichern={speichernFeld(feld)} label={alt}/>
            <img src={bild} alt={alt} title={alt} width="40" className="ml-1"></img>
        </div>
    )

    return (
        <div>
            <h5 className="mt-2 mb-2">Bestellung</h5>
            <Form.Row className="align-items-center">
                <Col xs="auto" className="mb-2 d-flex align-items-center mr-3">
                    <Form.Label className="mb-0 mr-2">Abholung:</Form.Label>
                    <Form.Control as="select" style={{"width":"auto", "minWidth":"150px"}}
                        value={abholung === 2 ? "2" : "1"} onChange={abholungGeändert}>
                        <option value="1">{props.bezErsterTag}</option>
                        <option value="2">{props.bezZweiterTag}</option>
                    </Form.Control>
                </Col>

                <Col xs="auto" className="mb-2 d-flex align-items-center">
                    {anzahlFeld("ganze", ganze, setGanze, chicken_full, "Ganze")}
                    {anzahlFeld("halbe", halbe, setHalbe, chicken_half, "Halbe")}
                    {anzahlFeld("viertel", viertel, setViertel, chicken_quart, "Viertel")}
                </Col>

                <Col xs="auto" className="mb-2 d-flex align-items-center mr-3">
                    <Form.Label className="mb-0 mr-2">Innereien:</Form.Label>
                    <ZahlFeld wert={innereien} setWert={setInnereien} onSpeichern={speichernFeld("innereien")} label="Innereien"/>
                </Col>

                <Col className="mb-2" style={{"minWidth":"250px"}}>
                    <Form.Control as="textarea" rows={1}
                        value={notiz}
                        placeholder="Notiz eintragen"
                        onBlur={() => speichern()}
                        onChange={e => setNotiz(e.target.value)}
                    />
                </Col>
            </Form.Row>
        </div>
    )
}


// Ein Zahlenfeld pro Gewichtsklasse, wie die Felder der Bestellung.
const WunschFeld = ({label, wert, onSpeichern}) => {
    const [text, setText] = useState(String(wert))
    useEffect(() => setText(String(wert)), [wert])

    const speichern = (n) => {
        const neu = Math.max(0, n !== undefined ? n : (parseInt(text) || 0))
        setText(String(neu))
        if (neu !== wert) onSpeichern(neu)
    }

    return (
        <div className="d-flex align-items-center mr-3">
            <span className={"wunsch-label" + (wert > 0 ? " wunsch-aktiv" : "")}>{label}</span>
            <ZahlFeld wert={text} setWert={setText} onSpeichern={speichern} breite={40} label={"Gewicht " + label}/>
        </div>
    )
}

const Gewichtswunsch = (props) => {
    const wunsch = props.gewichtswunsch || {}
    const zugeordnet = sumGewichtswunsch(wunsch)
    const anzahl = (props.ganze || 0) + (props.halbe || 0) + (props.viertel || 0)

    const speichern = (key, n) => {
        props.customerOrderChanged(props.id, {"gewichtswunsch": {...wunsch, [key]: n}})
    }

    let hinweis = null
    if (zugeordnet > 0 && zugeordnet === anzahl) {
        hinweis = <span className="text-success" title="Gewichtswünsche passen zur Bestellung">✓ passt</span>
    } else if (zugeordnet > 0) {
        hinweis = <span style={{"color":"#b37400"}} title={zugeordnet + " Gewichtswünsche eingetragen, aber " + anzahl + " Hähnchen bestellt"}>
            ⚠ {zugeordnet} von {anzahl}
        </span>
    }

    return (
        <div className="d-flex align-items-center flex-wrap">
            <span className="mr-2">Gewicht:</span>
            {GEWICHTSKLASSEN.map(k => (
                <WunschFeld key={k.key} label={k.label} wert={wunsch[k.key] || 0}
                    onSpeichern={n => speichern(k.key, n)}/>
            ))}
            {hinweis && <span className="font-weight-bold small">{hinweis}</span>}
        </div>
    )
}


// Mehrere Zusätze (z.B. Lammfleisch, Honig) mit jeweils Bezeichnung und Betrag.
const Zusaetze = (props) => {

    const preisAlsText = (preis) => (preis ? Number(preis).toFixed(2).replace(".", ",") : "")

    const [zeilen, setZeilen] = useState(() =>
        (props.zusaetze || []).map(z => ({"bezeichnung": z.bezeichnung || "", "preis": preisAlsText(z.preis)}))
    )
    const [fokusIndex, setFokusIndex] = useState(null)

    // neu hinzugefügte Zeile direkt fokussieren
    useEffect(() => {
        if (fokusIndex !== null) {
            const el = document.getElementById("zusatzText_" + props.id + "_" + fokusIndex)
            if (el) el.focus()
            setFokusIndex(null)
        }
    }, [fokusIndex, props.id])

    const speichern = (liste) => {
        const geparst = liste.map(z => ({"bezeichnung": z.bezeichnung.trim(), "preis": parseBetrag(z.preis)}))
        if (geparst.some(z => isNaN(z.preis))) {
            return // ungültiger Betrag ist rot markiert, wird erst gespeichert wenn korrigiert
        }
        props.customerOrderChanged(props.id, {
            "zusaetze": geparst.filter(z => z.bezeichnung !== "" || z.preis !== 0)
        })
    }

    const ändern = (index, feld, wert) => {
        setZeilen(zeilen.map((z, i) => i === index ? {...z, [feld]: wert} : z))
    }

    const preisVerlassen = (index) => {
        // Betrag schön formatieren ("3,5" -> "3,50")
        const neu = zeilen.map((z, i) => {
            if (i !== index) return z
            const betrag = parseBetrag(z.preis)
            return isNaN(betrag) ? z : {...z, "preis": preisAlsText(betrag)}
        })
        setZeilen(neu)
        speichern(neu)
    }

    const hinzufügen = () => {
        setZeilen([...zeilen, {"bezeichnung": "", "preis": ""}])
        setFokusIndex(zeilen.length)
    }

    const entfernen = (index) => {
        const neu = zeilen.filter((_, i) => i !== index)
        setZeilen(neu)
        speichern(neu)
    }

    const textEnter = (e, index) => {
        if (e.key === 'Enter') {
            e.preventDefault()
            const preisFeld = document.getElementById("zusatzPreis_" + props.id + "_" + index)
            if (preisFeld) preisFeld.focus()
        }
    }

    const summe = zeilen.reduce((s, z) => s + (parseBetrag(z.preis) || 0), 0)

    return (
        <div className="mt-3">
            <h5 className="mb-2">Zusätze</h5>
            {zeilen.map((z, i) => (
                <Form.Row key={i} className="mb-2 align-items-center">
                    <Col xs={7} md={5} lg={4}>
                        <FormControl
                            id={"zusatzText_" + props.id + "_" + i}
                            placeholder="z.B. Lammfleisch, Hack, Honig"
                            value={z.bezeichnung}
                            onChange={e => ändern(i, "bezeichnung", e.target.value)}
                            onBlur={() => speichern(zeilen)}
                            onKeyDown={e => textEnter(e, i)}
                        />
                    </Col>
                    <Col xs={3} md={2}>
                        <InputGroup>
                            <FormControl
                                id={"zusatzPreis_" + props.id + "_" + i}
                                className="text-right"
                                inputMode="decimal"
                                placeholder="0,00"
                                value={z.preis}
                                isInvalid={isNaN(parseBetrag(z.preis))}
                                onChange={e => ändern(i, "preis", e.target.value)}
                                onBlur={() => preisVerlassen(i)}
                                onKeyDown={blurOnEnter}
                            />
                            <InputGroup.Append>
                                <InputGroup.Text>€</InputGroup.Text>
                            </InputGroup.Append>
                        </InputGroup>
                    </Col>
                    <Col xs="auto">
                        <Button variant="outline-danger" title="Zusatz entfernen" onClick={() => entfernen(i)}>✕</Button>
                    </Col>
                </Form.Row>
            ))}
            <Form.Row className="align-items-center">
                <Col xs={7} md={5} lg={4}>
                    <Button variant="outline-primary" size="sm" onClick={hinzufügen}>+ Zusatz hinzufügen</Button>
                </Col>
                {zeilen.length > 0 &&
                    <Col xs={3} md={2} className="text-right" style={{"borderTop":"2px solid #343a40", "paddingTop":"6px"}}>
                        <b>{formatEuro(summe)}</b>
                    </Col>
                }
            </Form.Row>
        </div>
    )
}


const VerkaufZeile = (props) => {

    const [show, setShow] = useState(false);

    const handleDrucken = () => {
        props.customerZeilePrint(props.id,  props.index)
        handleClose()
    }

    const handleClose = () => setShow(false)
    const handleShow = () => setShow(true);
    const handleLöschen = () => {
        handleClose()
        props.customerZeileRemoved(props.id, props.index)
    }

    const today = new Date();

    return (
        <>
        <Modal show={show} onHide={handleClose}>
            <Modal.Header closeButton>
            <Modal.Title>Verkaufszeile {props.index+1}</Modal.Title>
            </Modal.Header>
            <Modal.Body className="text-center">
                <h5><u>{today.toLocaleDateString('de-DE')}</u></h5>
                <h4>{props.name}</h4>
                <h4>{props.gramm.toLocaleString('de-DE')} gramm</h4>
                <h2><b>{formatEuro(berechnePreis(props.gramm, props.kilopreis))}</b></h2>
                <p><i> Wir wünschen guten Appetit!</i> 😋 </p>
            </Modal.Body>
            <Modal.Footer>
            <Button variant="danger" onClick={handleLöschen}>
                Zeile Löschen
            </Button>
            <Button variant="primary" onClick={handleDrucken}>
                Drucken
            </Button>
            <Button variant="secondary" onClick={handleClose}>
                Abbrechen
            </Button>
            </Modal.Footer>
        </Modal>
        <tr onClick={handleShow} style={{cursor:'pointer'}}>
            <td>{props.index+1}</td>
            <td>{props.gramm.toLocaleString('de-DE') + " g"}</td>
            <td className="text-right">{formatEuro(berechnePreis(props.gramm, props.kilopreis))}</td>
        </tr>
        </>
    )
}


const Verkauf = (props) => {

    const [show, setShow] = useState(false); //Modal to add new Row
    const [grammInput, setGrammInput] = useState("");
    const [grammFehler, setGrammFehler] = useState(false);

    const [deleteShow, setDeleteShow] = useState(false);
    const handleDeleteClose = () => setDeleteShow(false);
    const handleDeleteShow = () => setDeleteShow(true);

    const deleteButtonClicked = () => {
        handleDeleteClose()
        props.customerDelete(props.id)
    }

    const handleClose = () => {
        setGrammInput("")
        setGrammFehler(false)
        setShow(false);
    }
    const handleShow = () => {
        setGrammInput("")
        setGrammFehler(false)
        setShow(true)
        setTimeout(() => {
            const element = document.getElementById("grammInput");
            if (element) element.focus()
        }, 100);
    }

    const handleNeueZeile = (doPrint) => {
        const gramm = parseInt(grammInput)
        if (isNaN(gramm) || gramm <= 0){
            setGrammFehler(true)
            return
        }
        handleClose()
        props.customerZeileAdded(props.id, gramm, doPrint)
    }

    const handleKeypress = (e) => {
        if (e.key === "Enter") {
            handleNeueZeile(true);
        }
    };

    const gewichtSum = sumZeilen(props.zeilen)
    const haehnchenPreis = berechnePreis(gewichtSum, props.kilopreis)
    const zusatzSumme = sumZusaetze(props.zusaetze)

    return (
        <Row>
            <Modal show={show} onHide={handleClose}>
                <Modal.Header closeButton>
                <Modal.Title>Neue Verkaufszeile</Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    <InputGroup size="lg">
                        <Form.Control id="grammInput" type="number" placeholder="Gewicht" step="1" min="0"
                            value={grammInput} isInvalid={grammFehler}
                            onChange={e => { setGrammInput(e.target.value); setGrammFehler(false) }} onKeyDown={handleKeypress}/>
                        <InputGroup.Append>
                            <InputGroup.Text>g</InputGroup.Text>
                        </InputGroup.Append>
                    </InputGroup>
                    {grammFehler
                        ? <small className="text-danger">Bitte ein Gewicht in Gramm eingeben.</small>
                        : <small className="text-muted">Enter = Speichern und Drucken</small>}
                </Modal.Body>
                <Modal.Footer>
                     <Button variant="secondary" onClick={handleClose}>
                        Abbrechen
                    </Button>
                    <Button variant="primary" onClick={() => handleNeueZeile(false)}>
                        Speichern
                    </Button>
                    <Button variant="primary" onClick={() => handleNeueZeile(true)}>
                        Speichern und Drucken
                    </Button>
                </Modal.Footer>
            </Modal>

            <Modal show={deleteShow} onHide={handleDeleteClose}>
                <Modal.Header closeButton>
                <Modal.Title>Achtung</Modal.Title>
                </Modal.Header>
                <Modal.Body><h4>Möchtest du {props.name || "diesen Kunden"} wirklich entfernen?</h4></Modal.Body>
                <Modal.Footer>
                <Button variant="primary" onClick={handleDeleteClose}>
                    Ups, nein!
                </Button>
                <Button variant="danger" onClick={deleteButtonClicked}>
                    Ja, sicher!
                </Button>
                </Modal.Footer>
            </Modal>

            <Col md={7} lg={6}>
                <h5 className="mb-2">Verkauf</h5>
                <Table striped bordered hover size="sm" className="mb-2">
                    <thead>
                        <tr>
                            <th style={{"width":"50px"}}>#</th>
                            <th>Gewicht</th>
                            <th className="text-right">Preis</th>
                        </tr>
                    </thead>
                    <tbody>
                        {props.zeilen.map((gramm, i) => (
                            <VerkaufZeile
                                key={props.id + "_" + i}
                                id={props.id}
                                name={props.name}
                                gramm={gramm}
                                index={i}
                                kilopreis={props.kilopreis}
                                customerZeileRemoved={props.customerZeileRemoved}
                                customerZeilePrint={props.customerZeilePrint}
                            />
                        ))}
                        {props.zeilen.length === 0 &&
                            <tr><td colSpan={3} className="text-center text-muted">Noch nichts abgewogen</td></tr>
                        }
                    </tbody>
                </Table>
                <div className="text-center">
                    <Button onClick={handleShow}>+ Neue Zeile</Button>
                </div>
            </Col>

            <Col md={5} lg={{span: 4, offset: 2}} className="d-flex flex-column mt-3 mt-md-0">
                <h5 className="mb-2">Abrechnung</h5>
                <Table size="sm" className="mb-3" style={{"fontSize":"1.1em"}}>
                    <tbody>
                        <tr>
                            <td>Hähnchen <span className="text-muted">({gewichtSum.toLocaleString('de-DE')} g)</span></td>
                            <td className="text-right">{formatEuro(haehnchenPreis)}</td>
                        </tr>
                        <tr>
                            <td>Zusätze</td>
                            <td className="text-right">{formatEuro(zusatzSumme)}</td>
                        </tr>
                        <tr style={{"borderTop":"2px solid #343a40"}}>
                            <td><b>Gesamt</b></td>
                            <td className="text-right"><b>{formatEuro(haehnchenPreis + zusatzSumme)}</b></td>
                        </tr>
                    </tbody>
                </Table>
                <div className="mt-auto text-right">
                    <Button variant="outline-danger" size="sm" onClick={handleDeleteShow}>
                        {props.name || "Kunde"} permanent entfernen
                    </Button>
                </div>
            </Col>
        </Row>
    )
}

const Kunde = (props) => {

    let tagesString = "Unbekannt"
    if (props.abholung === 1){
        tagesString = props.bezErsterTag
    }else if (props.abholung === 2){
        tagesString = props.bezZweiterTag
    }

    const gewichtSum = sumZeilen(props.zeilen)
    const zusatzSumme = sumZusaetze(props.zusaetze)
    const haehnchenPreis = berechnePreis(gewichtSum, props.kilopreis)
    const anzahl = (parseFloat(props.ganze) || 0) + (parseFloat(props.halbe) || 0) + (parseFloat(props.viertel) || 0)
    const tagKlasse = props.abholung === 2 ? "tag-2" : "tag-1"

    // Ein gerade neu angelegter Kunde wird einmalig aufgeklappt und das Namensfeld fokussiert.
    useEffect(() => {
        if (props.id === props.neusteKundenId && props.name === ""){
            const element = document.querySelector("div[id='"+props.id+"']");
            if (element){
                simulateMouseClick(element);
                setTimeout(() => {
                    const input = document.getElementById("nameInput_"+props.id)
                    if (input) input.focus()
                }, 300);
            }
        }
    // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [])

    const label = (text) => <div className="text-muted small">{text}</div>

    return(
        <Card className={"kunde-karte " + tagKlasse}>
            <Accordion.Toggle id={props.id} as={Card.Header} eventKey={props.id} style={{cursor:'pointer'}}>
                <Row className="align-items-center">
                    <Col lg={2}>
                        <h4 className="mb-0">{props.name || <i className="text-muted">Neuer Kunde</i>} ({anzahl})</h4>
                    </Col>
                    <Col lg={1}>
                        {label("Abholung")}<span className={"tag-pill " + tagKlasse}>{tagesString}</span>
                    </Col>
                    <Col lg={2}>
                        <div className="d-flex align-items-center">
                            <b className="mr-1">{props.ganze}</b><img src={chicken_full} height="35" alt="Ganze" title="Ganze" className="mr-3"></img>
                            <b className="mr-1">{props.halbe}</b><img src={chicken_half} height="35" alt="Halbe" title="Halbe" className="mr-3"></img>
                            <b className="mr-1">{props.viertel}</b><img src={chicken_quart} height="35" alt="Viertel" title="Viertel"></img>
                        </div>
                    </Col>
                    <Col lg={1}>
                        {label("Innereien")}<b>{props.innereien}</b>
                    </Col>
                    <Col lg={2}>
                        {label("Notiz")}<b style={{"color":"#dc3545", "whiteSpace":"pre-line"}}>{props.notiz}</b>
                    </Col>
                    <Col lg={1}>
                        {label("Gewicht")}<b>{gewichtSum.toLocaleString('de-DE') + " g"}</b>
                    </Col>
                    <Col lg={1}>
                        {label("Summe")}<b>{formatEuro(haehnchenPreis + zusatzSumme)}</b>
                        {zusatzSumme !== 0 &&
                            <div className="small text-muted" title={"davon Zusätze: " + formatEuro(zusatzSumme)}>inkl. Zusätze</div>}
                    </Col>
                    <Col lg={1}>
                        {label("Bezahlt")}
                        <span
                            className="bezahlt-schalter"
                            title={props.bezahlt ? "Bezahlt – klicken für „nicht bezahlt“" : "Nicht bezahlt – klicken für „bezahlt“"}
                            onClick={(e) => { e.stopPropagation(); props.customerBezahlt(props.id, !props.bezahlt) }}
                        >
                            {props.bezahlt ? <img src={paid} alt="Ja" width="30"></img> : <img src={unpaid} alt="Nein" width="26"></img>}
                        </span>
                    </Col>
                    <Col lg={1}
                        style={{"textAlign":"center", "cursor":"pointer"}}
                        onClick={(e) => { e.stopPropagation(); props.toggleKundeSelected(props.id) }}
                        title="Zur Sammelauswahl hinzufügen"
                    >
                        <input
                            type="checkbox"
                            checked={props.selected}
                            readOnly
                            style={{"width":"28px", "height":"28px", "pointerEvents":"none"}}
                        />
                    </Col>
                </Row>
            </Accordion.Toggle>
            <Accordion.Collapse eventKey={props.id}>
                <Card.Body>
                    <Kundeninfo {...props}/>
                    <Bestellung {...props}/>
                    <Zusaetze {...props}/>
                    <hr/>
                    <Verkauf {...props}/>
                </Card.Body>
            </Accordion.Collapse>
        </Card>
    )
}

export default Kunde;
