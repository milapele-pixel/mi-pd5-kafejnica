"""PD5 kafejnīcas lietotnes testi. ŠO FAILU NEMAINĪT.

Lietošana:
    python testi.py          visi 26 testi
    python testi.py db       datu bāzes shēma (7)
    python testi.py sql      SQL vaicājumi (3)
    python testi.py api      REST API (13)
    python testi.py ui       saskarnes faili (3)
"""
import importlib
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

MAPE = Path(__file__).resolve().parent
sys.path.insert(0, str(MAPE))


class Neizdevas(Exception):
    pass


def parbaudi(nosacijums, zinojums):
    if not nosacijums:
        raise Neizdevas(zinojums)


def lasit(fails, kad):
    cels = MAPE / fails
    if not cels.exists():
        raise Neizdevas(f"nav faila {fails} (to izveido {kad})")
    return cels.read_text(encoding="utf-8")


# ---------- Datu bāze ----------

def db_ar_shemu(ar_datiem=True):
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    try:
        db.executescript(lasit("shema.sql", "U2"))
    except sqlite3.Error as e:
        raise Neizdevas(f"shema.sql kļūda: {e}")
    if ar_datiem:
        try:
            db.executescript(lasit("sakuma_dati.sql", "U0"))
        except sqlite3.Error as e:
            raise Neizdevas(f"sakuma_dati.sql neielādējas ar šo shēmu: {e}")
    return db


def jabut_kludai(db, sql, params, ko):
    try:
        db.execute(sql, params)
    except sqlite3.IntegrityError:
        return
    raise Neizdevas(f"datubāze pieņēma nederīgus datus: {ko}")


KOLONNAS = {
    "edieni": {"id", "nosaukums", "kategorija", "cena_centi", "pieejams"},
    "pasutijumi": {"id", "klients", "izveidots", "statuss"},
    "pasutijuma_rindas": {"id", "pasutijuma_id", "ediena_id", "daudzums", "cena_centi"},
}


def d1():
    db = db_ar_shemu(ar_datiem=False)
    for tabula, gaid in KOLONNAS.items():
        ir = {r[1] for r in db.execute(f"PRAGMA table_info({tabula})")}
        parbaudi(ir, f"nav tabulas {tabula}")
        parbaudi(gaid <= ir, f"tabulā {tabula} trūkst kolonnu: {', '.join(sorted(gaid - ir))}")


def d2():
    db = db_ar_shemu()
    for tabula, gaid in (("edieni", 8), ("pasutijumi", 5), ("pasutijuma_rindas", 10)):
        ir = db.execute(f"SELECT COUNT(*) FROM {tabula}").fetchone()[0]
        parbaudi(ir == gaid, f"tabulā {tabula} gaidītas {gaid} rindas, ir {ir}")


def d3():
    db = db_ar_shemu()
    sql = "INSERT INTO edieni (nosaukums, kategorija, cena_centi) VALUES (?, ?, ?)"
    jabut_kludai(db, sql, ("Ūdens", "dzēriens", 0), "cena_centi = 0")
    jabut_kludai(db, sql, ("Pelmeņi", "zupa", 300), "kategorija 'zupa'")


def d4():
    db = db_ar_shemu()
    sql = "INSERT INTO edieni (nosaukums, kategorija, cena_centi) VALUES (?, ?, ?)"
    jabut_kludai(db, sql, ("Kafija", "dzēriens", 260), "otrs ēdiens ar nosaukumu 'Kafija'")
    db.execute(sql, ("Limonāde", "dzēriens", 300))
    ir = db.execute("SELECT pieejams FROM edieni WHERE nosaukums = 'Limonāde'").fetchone()[0]
    parbaudi(ir == 1, f"pieejams noklusējumam jābūt 1, ir {ir!r}")


def d5():
    db = db_ar_shemu()
    db.execute("INSERT INTO pasutijumi (klients) VALUES ('Tests')")
    statuss, izveidots = db.execute(
        "SELECT statuss, izveidots FROM pasutijumi WHERE klients = 'Tests'").fetchone()
    parbaudi(statuss == "jauns", f"statusa noklusējumam jābūt 'jauns', ir {statuss!r}")
    parbaudi(izveidots, "izveidots noklusējumam jābūt pašreizējam laikam")
    jabut_kludai(db, "INSERT INTO pasutijumi (klients, statuss) VALUES (?, ?)",
                 ("Tests", "pazudis"), "statuss 'pazudis'")


def d6():
    db = db_ar_shemu()
    sql = ("INSERT INTO pasutijuma_rindas (pasutijuma_id, ediena_id, daudzums, cena_centi) "
           "VALUES (5, 1, ?, 250)")
    jabut_kludai(db, sql, (0,), "daudzums 0")
    jabut_kludai(db, sql, (11,), "daudzums 11")
    db.execute(sql, (10,))


def d7():
    db = db_ar_shemu()
    sql = ("INSERT INTO pasutijuma_rindas (pasutijuma_id, ediena_id, daudzums, cena_centi) "
           "VALUES (?, ?, 1, 250)")
    jabut_kludai(db, sql, (999, 1), "rinda neeksistējošam pasūtījumam 999")
    jabut_kludai(db, sql, (1, 999), "rinda neeksistējošam ēdienam 999")


# ---------- SQL vaicājumi ----------

def vaicajums(fails, kolonnas, rindas):
    sql = lasit(f"vaicajumi/{fails}", "U2")
    db = db_ar_shemu()
    try:
        k = db.execute(sql)
    except sqlite3.Error as e:
        raise Neizdevas(f"{fails}: SQL kļūda: {e}")
    parbaudi(k.description is not None, f"{fails}: vaicājums neatgrieza rindas")
    ir_kol = [d[0] for d in k.description]
    parbaudi(ir_kol == kolonnas, f"{fails}: gaidītas kolonnas {kolonnas}, ir {ir_kol}")
    ir = [tuple(r) for r in k.fetchall()]
    parbaudi(ir == rindas, f"{fails}: gaidīts {rindas}, ir {ir}")


def q1():
    vaicajums("v1.sql", ["nosaukums", "kategorija", "cena_centi"], [
        ("Biezpiena plātsmaize", "deserts", 220), ("Medus kūka", "deserts", 390),
        ("Zāļu tēja", "dzēriens", 200), ("Kafija", "dzēriens", 250),
        ("Kapučīno", "dzēriens", 320), ("Kruasāns", "ēdiens", 280),
        ("Sviestmaize ar lasi", "ēdiens", 590)])


def q2():
    vaicajums("v2.sql", ["id", "klients", "kopsumma_centi"], [
        (1, "Anna", 780), (2, "Jānis", 650), (3, "Līga", 690),
        (4, "Anna", 690), (5, "Pēteris", 1230)])


def q3():
    vaicajums("v3.sql", ["nosaukums", "pardots"], [
        ("Kafija", 3), ("Kapučīno", 3), ("Biezpiena plātsmaize", 2)])


# ---------- REST API ----------

_lietotne = None


def lietotne():
    global _lietotne
    if _lietotne is None:
        lasit("app.py", "U3")
        try:
            _lietotne = importlib.import_module("app").app
        except ModuleNotFoundError as e:
            if e.name == "flask":
                raise Neizdevas("nav instalēts Flask: python -m pip install -r requirements.txt")
            raise Neizdevas(f"app.py neizdodas ielādēt: {e}")
        except Exception as e:
            raise Neizdevas(f"app.py neizdodas ielādēt: {type(e).__name__}: {e}")
    return _lietotne


class Klients:
    """Katram testam jauna datubāze ar sākuma datiem."""

    def __enter__(self):
        app = lietotne()
        self.mape = tempfile.mkdtemp(prefix="pd5_")
        app.config["KAFEJNICA_DB"] = str(Path(self.mape) / "tests.db")
        app.config["TESTING"] = True
        self.c = app.test_client()
        return self

    def __exit__(self, *a):
        shutil.rmtree(self.mape, ignore_errors=True)

    def _izsaukt(self, metode, url, **kw):
        try:
            atb = getattr(self.c, metode)(url, **kw)
        except Exception as e:
            raise Neizdevas(f"{metode.upper()} {url}: servera kļūda {type(e).__name__}: {e}")
        return atb

    def get(self, url):
        return self._izsaukt("get", url)

    def post(self, url, dati):
        return self._izsaukt("post", url, json=dati)

    def patch(self, url, dati):
        return self._izsaukt("patch", url, json=dati)


def statuss(atb, gaid, ko):
    parbaudi(atb.status_code == gaid,
             f"{ko}: gaidīts statuss {gaid}, ir {atb.status_code} {atb.get_data(as_text=True)[:120]}")
    if atb.status_code >= 400:
        j = atb.get_json(silent=True)
        parbaudi(isinstance(j, dict) and j.get("kluda"), f"{ko}: atbildē jābūt {{\"kluda\": \"...\"}}")
    return atb.get_json(silent=True)


def a1():
    with Klients() as k:
        j = statuss(k.get("/api/edieni"), 200, "GET /api/edieni")
        parbaudi(isinstance(j, list), "atbildei jābūt sarakstam")
        nos = [e.get("nosaukums") for e in j]
        parbaudi("Dienas zupa" not in nos, "ēdienkartē nedrīkst būt nepieejamā 'Dienas zupa' (P3)")
        parbaudi(len(j) == 7, f"gaidīti 7 ēdieni, ir {len(j)}")
        parbaudi(nos[0] == "Biezpiena plātsmaize" and nos[-1] == "Sviestmaize ar lasi",
                 f"nepareiza secība: {nos}")


def a2():
    with Klients() as k:
        j = statuss(k.get("/api/edieni"), 200, "GET /api/edieni")
        for e in j:
            trukst = {"id", "nosaukums", "kategorija", "cena_centi"} - set(e)
            parbaudi(not trukst, f"ēdienam trūkst lauku: {', '.join(sorted(trukst))}")
        kafija = next(e for e in j if e["nosaukums"] == "Kafija")
        parbaudi(kafija["cena_centi"] == 250 and kafija["id"] == 1, f"nepareizi kafijas dati: {kafija}")


MARTA = {"klients": "Marta", "rindas": [{"ediena_id": 2, "daudzums": 2}, {"ediena_id": 7, "daudzums": 1}]}


def a3():
    with Klients() as k:
        j = statuss(k.post("/api/pasutijumi", MARTA), 201, "POST /api/pasutijumi")
        gaid = {"id": 6, "klients": "Marta", "statuss": "jauns", "kopsumma_centi": 1030}
        for lauks, v in gaid.items():
            parbaudi(j.get(lauks) == v, f"laukam {lauks} jābūt {v!r}, ir {j.get(lauks)!r}")


def a4():
    with Klients() as k:
        j = statuss(k.get("/api/pasutijumi/3"), 200, "GET /api/pasutijumi/3")
        parbaudi(j.get("klients") == "Līga" and j.get("statuss") == "izsniegts",
                 f"nepareizs klients vai statuss: {j}")
        parbaudi(j.get("izveidots") == "2026-12-02 08:05:00", f"nepareizs izveidots: {j.get('izveidots')!r}")
        parbaudi(j.get("kopsumma_centi") == 690, f"kopsummai jābūt 690, ir {j.get('kopsumma_centi')!r}")
        rindas = j.get("rindas") or []
        kap = [r for r in rindas if r.get("nosaukums") == "Kapučīno"]
        parbaudi(len(rindas) == 2 and kap, f"gaidītas 2 rindas ar Kapučīno, ir {rindas}")
        parbaudi(kap[0].get("cena_centi") == 300 and kap[0].get("daudzums") == 1,
                 "kapučīno cenai jābūt 300 (cena pasūtīšanas brīdī), nevis pašreizējai 320")


def a5():
    with Klients() as k:
        statuss(k.get("/api/pasutijumi/999"), 404, "GET /api/pasutijumi/999")


def a6():
    with Klients() as k:
        r = [{"ediena_id": 1, "daudzums": 1}]
        statuss(k.post("/api/pasutijumi", {"klients": "   ", "rindas": r}), 400, "tukšs klients")
        statuss(k.post("/api/pasutijumi", {"klients": "A" * 41, "rindas": r}), 400, "41 rakstzīmes vārds")
        statuss(k.post("/api/pasutijumi", {"rindas": r}), 400, "bez lauka klients")


def a7():
    with Klients() as k:
        statuss(k.post("/api/pasutijumi", {"klients": "Marta", "rindas": []}), 400, "tukšas rindas")
        statuss(k.post("/api/pasutijumi", {"klients": "Marta"}), 400, "bez lauka rindas")


def a8():
    with Klients() as k:
        for d in (0, 11, 2.5):
            dati = {"klients": "Marta", "rindas": [{"ediena_id": 1, "daudzums": d}]}
            statuss(k.post("/api/pasutijumi", dati), 400, f"daudzums {d}")


def a9():
    with Klients() as k:
        for eid, ko in ((6, "nepieejams ēdiens 6"), (99, "neeksistējošs ēdiens 99")):
            dati = {"klients": "Marta", "rindas": [{"ediena_id": 1, "daudzums": 1}, {"ediena_id": eid, "daudzums": 1}]}
            statuss(k.post("/api/pasutijumi", dati), 400, ko)
        atb = k.get("/api/pasutijumi/6")
        parbaudi(atb.status_code == 404,
                 "pēc kļūdaina pieprasījuma datubāzē nedrīkst palikt pasūtījums Nr. 6 (P4)")


def a10():
    with Klients() as k:
        dati = {"klients": "Ilze", "rindas": [{"ediena_id": 1, "daudzums": 2}, {"ediena_id": 1, "daudzums": 3}]}
        j = statuss(k.post("/api/pasutijumi", dati), 201, "viens ēdiens divreiz")
        parbaudi(j.get("kopsumma_centi") == 1250, f"kopsummai jābūt 1250, ir {j.get('kopsumma_centi')!r}")
        g = statuss(k.get(f"/api/pasutijumi/{j.get('id')}"), 200, "GET jaunais pasūtījums")
        rindas = g.get("rindas") or []
        parbaudi(len(rindas) == 1 and rindas[0].get("daudzums") == 5,
                 f"rindas jāapvieno vienā ar daudzumu 5 (P2), ir {rindas}")
        dati = {"klients": "Ilze", "rindas": [{"ediena_id": 1, "daudzums": 6}, {"ediena_id": 1, "daudzums": 5}]}
        statuss(k.post("/api/pasutijumi", dati), 400, "apvienotais daudzums 11")


def a11():
    with Klients() as k:
        for jauns in ("gatavo", "gatavs", "izsniegts"):
            j = statuss(k.patch("/api/pasutijumi/5", {"statuss": jauns}), 200, f"PATCH uz {jauns}")
            parbaudi(j.get("statuss") == jauns and j.get("rindas"),
                     f"atbildē jābūt pasūtījumam ar statusu {jauns!r} un rindām")
        g = statuss(k.get("/api/pasutijumi/5"), 200, "GET /api/pasutijumi/5")
        parbaudi(g.get("statuss") == "izsniegts", "statusa maiņa nav saglabāta datubāzē")


def a12():
    with Klients() as k:
        statuss(k.patch("/api/pasutijumi/5", {"statuss": "gatavs"}), 400, "jauns → gatavs (pārlec soli, P1)")
        statuss(k.patch("/api/pasutijumi/1", {"statuss": "jauns"}), 400, "izsniegts → jauns (atpakaļ, P1)")
        statuss(k.patch("/api/pasutijumi/5", {"statuss": "pazudis"}), 400, "neeksistējošs statuss")


def a13():
    with Klients() as k:
        statuss(k.patch("/api/pasutijumi/999", {"statuss": "gatavo"}), 404, "PATCH /api/pasutijumi/999")


# ---------- Saskarne ----------

def s1():
    with Klients() as k:
        atb = k.get("/")
        parbaudi(atb.status_code == 200, f"GET / gaidīts 200, ir {atb.status_code} (vai ir static/index.html?)")
        html = atb.get_data(as_text=True)
        for i in ("edienkarte", "pasutijuma-forma", "statuss"):
            parbaudi(f'id="{i}"' in html, f'index.html nav elementa ar id="{i}"')


def s2():
    html = lasit("static/index.html", "U4")
    parbaudi("style.css" in html, "index.html nepievieno style.css")
    with Klients() as k:
        atb = k.get("/style.css")
        parbaudi(atb.status_code == 200, f"GET /style.css gaidīts 200, ir {atb.status_code}")


def s3():
    html = lasit("static/index.html", "U4")
    parbaudi("app.js" in html, "index.html nepievieno app.js")
    with Klients() as k:
        atb = k.get("/app.js")
        parbaudi(atb.status_code == 200, f"GET /app.js gaidīts 200, ir {atb.status_code}")
        js = atb.get_data(as_text=True)
        for url in ("/api/edieni", "/api/pasutijumi"):
            parbaudi(url in js, f"app.js neizsauc {url}")


TESTI = {
    "db": [
        ("D1 shema.sql izveido 3 tabulas ar visām kolonnām", d1),
        ("D2 sakuma_dati.sql ielādējas: 8 ēdieni, 5 pasūtījumi, 10 rindas", d2),
        ("D3 edieni: cena > 0 un tikai atļautās kategorijas", d3),
        ("D4 edieni: unikāls nosaukums, pieejams pēc noklusējuma 1", d4),
        ("D5 pasutijumi: statuss pēc noklusējuma 'jauns', citi noraidīti", d5),
        ("D6 pasutijuma_rindas: daudzums tikai 1–10", d6),
        ("D7 pasutijuma_rindas: ārējās atslēgas", d7),
    ],
    "sql": [
        ("Q1 v1.sql ēdienkarte", q1),
        ("Q2 v2.sql pasūtījumu kopsummas", q2),
        ("Q3 v3.sql populārākie ēdieni", q3),
    ],
    "api": [
        ("A1 GET /api/edieni: 7 pieejamie ēdieni pareizā secībā", a1),
        ("A2 GET /api/edieni: katram ēdienam visi lauki", a2),
        ("A3 POST /api/pasutijumi: derīgs pasūtījums → 201", a3),
        ("A4 GET /api/pasutijumi/3: rindas un vēsturiskā cena", a4),
        ("A5 GET /api/pasutijumi/999 → 404", a5),
        ("A6 POST: nederīgs klienta vārds → 400", a6),
        ("A7 POST: nav rindu → 400", a7),
        ("A8 POST: daudzums ārpus 1–10 → 400", a8),
        ("A9 POST: nepieejams ēdiens → 400, nekas nav saglabāts", a9),
        ("A10 POST: viens ēdiens divreiz → rindas apvienotas", a10),
        ("A11 PATCH: statuss pa vienam solim uz priekšu → 200", a11),
        ("A12 PATCH: neatļauta statusa maiņa → 400", a12),
        ("A13 PATCH /api/pasutijumi/999 → 404", a13),
    ],
    "ui": [
        ("S1 GET / atgriež lapu ar 3 sadaļām", s1),
        ("S2 style.css pievienots un pieejams", s2),
        ("S3 app.js pievienots un izsauc API", s3),
    ],
}


def main():
    grupas = sys.argv[1:] or list(TESTI)
    nezinamas = [g for g in grupas if g not in TESTI]
    if nezinamas:
        sys.exit(f"Nezināma grupa: {', '.join(nezinamas)}. Izvēlies: {', '.join(TESTI)}")
    ok = kopa = 0
    for g in grupas:
        print(f"--- {g} ---")
        for nos, f in TESTI[g]:
            kopa += 1
            try:
                f()
                ok += 1
                print("OK   ", nos)
            except Neizdevas as e:
                print("KĻŪDA", nos, "→", e)
            except Exception as e:
                print("KĻŪDA", nos, "→", f"{type(e).__name__}: {e}")
    print(f"{ok}/{kopa} testi izdevās")
    sys.exit(0 if ok == kopa else 1)


if __name__ == "__main__":
    main()
