CREATE TABLE edieni (
    id INTEGER PRIMARY KEY,
    nosaukums TEXT NOT NULL UNIQUE,
    kategorija TEXT NOT NULL CHECK (kategorija IN ('dzēriens', 'ēdiens', 'deserts')),
    cena_centi INTEGER NOT NULL CHECK (typeof(cena_centi) = 'integer' AND cena_centi > 0),
    pieejams INTEGER NOT NULL DEFAULT 1 CHECK (pieejams IN (0, 1))
);

CREATE TABLE pasutijumi (
    id INTEGER PRIMARY KEY,
    klients TEXT NOT NULL,
    izveidots TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    statuss TEXT NOT NULL DEFAULT 'jauns'
        CHECK (statuss IN ('jauns', 'gatavo', 'gatavs', 'izsniegts'))
);

CREATE TABLE pasutijuma_rindas (
    id INTEGER PRIMARY KEY,
    pasutijuma_id INTEGER NOT NULL REFERENCES pasutijumi(id),
    ediena_id INTEGER NOT NULL REFERENCES edieni(id),
    daudzums INTEGER NOT NULL CHECK (typeof(daudzums) = 'integer' AND daudzums BETWEEN 1 AND 10),
    cena_centi INTEGER NOT NULL CHECK (typeof(cena_centi) = 'integer')
);
