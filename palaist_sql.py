"""Izpilda SQL vaicājumu ar svaigiem sākuma datiem un parāda rezultātu tabulā.

Lietošana:
    python palaist_sql.py vaicajumi/v1.sql
    python palaist_sql.py "SELECT * FROM edieni"

Katru reizi atmiņā izveido jaunu datubāzi no shema.sql un sakuma_dati.sql,
tāpēc fails kafejnica.db netiek mainīts. ŠO FAILU NEMAINĪT.
"""
import sqlite3
import sys
from pathlib import Path

MAPE = Path(__file__).resolve().parent


def jauna_db():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    for fails in ("shema.sql", "sakuma_dati.sql"):
        cels = MAPE / fails
        if not cels.exists():
            sys.exit(f"Nav faila {fails}. Vispirms izveido datubāzes shēmu (U2).")
        db.executescript(cels.read_text(encoding="utf-8"))
    return db


def paradit(kolonnas, rindas):
    teksti = [[("NULL" if v is None else str(v)) for v in r] for r in rindas]
    platumi = [max([len(k)] + [len(r[i]) for r in teksti]) for i, k in enumerate(kolonnas)]
    print(" | ".join(k.ljust(p) for k, p in zip(kolonnas, platumi)))
    print("-+-".join("-" * p for p in platumi))
    for r in teksti:
        print(" | ".join(v.ljust(p) for v, p in zip(r, platumi)))
    print(f"({len(rindas)} rindas)")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    arg = sys.argv[1]
    sql = (MAPE / arg).read_text(encoding="utf-8") if arg.endswith(".sql") else arg
    db = jauna_db()
    try:
        kursors = db.execute(sql)
    except sqlite3.Error as e:
        sys.exit(f"SQL kļūda: {e}")
    if kursors.description is None:
        print("Vaicājums izpildīts (tas neatgrieza rindas).")
        return
    paradit([d[0] for d in kursors.description], kursors.fetchall())


if __name__ == "__main__":
    main()
