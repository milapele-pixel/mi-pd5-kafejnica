import sqlite3
from contextlib import closing
from pathlib import Path
from threading import Lock

from flask import Flask, request, send_from_directory


MAPE = Path(__file__).resolve().parent
STATUSA_PAREJAS = {
    "jauns": "gatavo",
    "gatavo": "gatavs",
    "gatavs": "izsniegts",
}
LIELAKAIS_ID = 2**63 - 1
datubazes_izveides_sledzene = Lock()

app = Flask(__name__, static_folder=None)
app.config["KAFEJNICA_DB"] = MAPE / "kafejnica.db"


def kluda(teksts, kods=400):
    return {"kluda": teksts}, kods


def atvert_datubazi():
    cels = Path(app.config["KAFEJNICA_DB"])
    with datubazes_izveides_sledzene:
        jauna = not cels.exists()
        db = sqlite3.connect(cels)
        try:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys = ON")
            if jauna:
                shema = (MAPE / "shema.sql").read_text(encoding="utf-8")
                sakuma_dati = (MAPE / "sakuma_dati.sql").read_text(encoding="utf-8")
                with db:
                    db.executescript(f"BEGIN;\n{shema}\n{sakuma_dati}\nCOMMIT;")
        except Exception:
            db.close()
            if jauna:
                cels.unlink(missing_ok=True)
            raise
    return db


def nolasit_pasutijumu(db, pasutijuma_id):
    if pasutijuma_id > LIELAKAIS_ID:
        return None

    pasutijums = db.execute(
        "SELECT id, klients, statuss, izveidots FROM pasutijumi WHERE id = ?",
        (pasutijuma_id,),
    ).fetchone()
    if pasutijums is None:
        return None

    rindas = [
        dict(rinda)
        for rinda in db.execute(
            """
            SELECT e.nosaukums, r.daudzums, r.cena_centi
            FROM pasutijuma_rindas AS r
            JOIN edieni AS e ON e.id = r.ediena_id
            WHERE r.pasutijuma_id = ?
            ORDER BY r.id
            """,
            (pasutijuma_id,),
        )
    ]
    return dict(pasutijums, rindas=rindas, kopsumma_centi=aprekinat_kopsummu(rindas))


def aprekinat_kopsummu(rindas):
    return sum(rinda["daudzums"] * rinda["cena_centi"] for rinda in rindas)


def apvienot_rindas(rindas):
    if not isinstance(rindas, list) or not rindas:
        raise ValueError("Pasūtījumā jābūt vismaz vienai ēdiena rindai.")
    if any(not isinstance(rinda, dict) for rinda in rindas):
        raise ValueError("Katrai pasūtījuma rindai jābūt JSON objektam.")

    ar_cenam = any("cena_centi" in rinda for rinda in rindas)
    apvienotas = {}
    for rinda in rindas:
        ediena_id = rinda.get("ediena_id")
        if type(ediena_id) is not int or not 1 <= ediena_id <= LIELAKAIS_ID:
            raise ValueError("Ēdiena numuram jābūt derīgam veselam skaitlim.")

        daudzums = rinda.get("daudzums")
        if type(daudzums) is not int or not 1 <= daudzums <= 10:
            raise ValueError("Daudzumam jābūt veselam skaitlim no 1 līdz 10.")

        cena = rinda.get("cena_centi")
        if ar_cenam and (type(cena) is not int or cena <= 0):
            raise ValueError("Katrā rindā jānorāda pozitīva vienības cena veselos centos.")

        ieraksts = apvienotas.setdefault(
            ediena_id, {"ediena_id": ediena_id, "daudzums": 0, "cena_centi": cena}
        )
        if ieraksts["cena_centi"] != cena:
            raise ValueError("Atkārtotās viena ēdiena rindās cenai jābūt vienādai.")
        ieraksts["daudzums"] += daudzums
        if ieraksts["daudzums"] > 10:
            raise ValueError("Viena ēdiena kopējais daudzums nedrīkst pārsniegt 10.")

    return apvienotas.values()


def parbaudit_cenas(db, rindas):
    aktualas_rindas = []
    cena_mainijusies = False
    for rinda in rindas:
        ediena_id = rinda["ediena_id"]
        ediens = db.execute(
            "SELECT cena_centi FROM edieni WHERE id = ? AND pieejams = 1",
            (ediena_id,),
        ).fetchone()
        if ediens is None:
            raise ValueError(f"Ēdiens ar numuru {ediena_id} nav pieejams.")

        redzeta_cena = rinda["cena_centi"]
        aktuala_cena = ediens["cena_centi"]
        if redzeta_cena is not None and redzeta_cena != aktuala_cena:
            cena_mainijusies = True
        aktualas_rindas.append(dict(rinda, cena_centi=aktuala_cena))

    return aktualas_rindas, cena_mainijusies


@app.get("/api/edieni")
def iegut_edienus():
    with closing(atvert_datubazi()) as db:
        rindas = db.execute(
            """
            SELECT id, nosaukums, kategorija, cena_centi
            FROM edieni
            WHERE pieejams = 1
            ORDER BY kategorija ASC, cena_centi ASC, id ASC
            """
        )
        return [dict(rinda) for rinda in rindas]


@app.post("/api/pasutijumi")
def izveidot_pasutijumu():
    dati = request.get_json(silent=True)
    if not isinstance(dati, dict):
        return kluda("Pieprasījumam jābūt JSON objektam.")

    klients = dati.get("klients")
    if not isinstance(klients, str) or not 1 <= len(klients.strip()) <= 40:
        return kluda("Klienta vārdam jābūt no 1 līdz 40 rakstzīmēm.")
    klients = klients.strip()

    try:
        rindas = apvienot_rindas(dati.get("rindas"))
        with closing(atvert_datubazi()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            aktualas_rindas, cena_mainijusies = parbaudit_cenas(db, rindas)
            kopsumma = aprekinat_kopsummu(aktualas_rindas)
            if cena_mainijusies:
                return {
                    "kluda": "Cena ir mainījusies. Lūdzu, apstiprini jauno kopsummu.",
                    "rindas": aktualas_rindas,
                    "kopsumma_centi": kopsumma,
                }, 409

            pasutijuma_id = db.execute(
                "INSERT INTO pasutijumi (klients) VALUES (?)", (klients,)
            ).lastrowid
            db.executemany(
                """
                INSERT INTO pasutijuma_rindas (pasutijuma_id, ediena_id, daudzums, cena_centi)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (pasutijuma_id, rinda["ediena_id"], rinda["daudzums"], rinda["cena_centi"])
                    for rinda in aktualas_rindas
                ],
            )
    except ValueError as iznemums:
        return kluda(str(iznemums))

    return {
        "id": pasutijuma_id,
        "klients": klients,
        "statuss": "jauns",
        "kopsumma_centi": kopsumma,
    }, 201


@app.get("/api/pasutijumi/<int:pasutijuma_id>")
def iegut_pasutijumu(pasutijuma_id):
    with closing(atvert_datubazi()) as db:
        pasutijums = nolasit_pasutijumu(db, pasutijuma_id)
    if pasutijums is None:
        return kluda("Pasūtījums nav atrasts.", 404)
    return pasutijums


@app.patch("/api/pasutijumi/<int:pasutijuma_id>")
def mainit_statusu(pasutijuma_id):
    with closing(atvert_datubazi()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        pasutijums = nolasit_pasutijumu(db, pasutijuma_id)
        if pasutijums is None:
            return kluda("Pasūtījums nav atrasts.", 404)

        dati = request.get_json(silent=True)
        if not isinstance(dati, dict):
            return kluda("Pieprasījumam jābūt JSON objektam.")
        if "vards" in dati and dati["vards"] != "barista":
            return kluda("Statusa maiņai norādītais vārds nav derīgs.")

        nakamais = STATUSA_PAREJAS.get(pasutijums["statuss"])
        if nakamais is None or dati.get("statuss") != nakamais:
            return kluda("Statusu drīkst mainīt tikai par vienu soli uz priekšu.")

        db.execute("UPDATE pasutijumi SET statuss = ? WHERE id = ?", (nakamais, pasutijuma_id))
        pasutijums["statuss"] = nakamais
        return pasutijums


@app.errorhandler(sqlite3.Error)
def datubazes_kluda(iznemums):
    app.logger.error("Datubāzes kļūda: %s", iznemums)
    return kluda("Neizdevās apstrādāt datus.", 500)


@app.get("/")
def sakumlapa():
    return send_from_directory(MAPE / "static", "index.html")


@app.get("/style.css")
def stils():
    return send_from_directory(MAPE / "static", "style.css")


@app.get("/app.js")
def skripts():
    return send_from_directory(MAPE / "static", "app.js")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
