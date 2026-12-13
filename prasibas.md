# Kafejnīca „Pupiņa”: pasūtījumu lietotne

## Ideja

Kafejnīcai „Pupiņa” vajag vienkāršu tīmekļa lietotni. Klients pārlūkā redz ēdienkarti,
izvēlas ēdienus un daudzumu, ievada savu vārdu un nosūta pasūtījumu. Klients pēc pasūtījuma
numura var pārbaudīt, vai pasūtījums ir gatavs. Barista maina pasūtījuma statusu
(šajā versijā tikai ar API, bez atsevišķas lapas).

Lietotnei ir trīs slāņi:

| Slānis | Tehnoloģija | Faili |
|---|---|---|
| Saskarne (ko redz lietotājs) | HTML, CSS, JavaScript | `static/index.html`, `static/style.css`, `static/app.js` |
| Serveris un REST API | Python + Flask | `app.py` |
| Datu bāze | SQLite + SQL | `shema.sql`, `sakuma_dati.sql`, `vaicajumi/*.sql` |

## Datu modelis

Visas naudas summas glabā **centos** (veseli skaitļi), lai izvairītos no noapaļošanas kļūdām.

### Tabula `edieni`

| Kolonna | Tips | Ierobežojumi |
|---|---|---|
| `id` | INTEGER | primārā atslēga, piešķir automātiski |
| `nosaukums` | TEXT | obligāts (NOT NULL), unikāls (UNIQUE) |
| `kategorija` | TEXT | obligāts; tikai `'dzēriens'`, `'ēdiens'` vai `'deserts'` (CHECK) |
| `cena_centi` | INTEGER | obligāts; lielāks par 0 (CHECK) |
| `pieejams` | INTEGER | obligāts; tikai 0 vai 1 (CHECK); noklusējums 1 |

### Tabula `pasutijumi`

| Kolonna | Tips | Ierobežojumi |
|---|---|---|
| `id` | INTEGER | primārā atslēga, piešķir automātiski |
| `klients` | TEXT | obligāts |
| `izveidots` | TEXT | obligāts; noklusējums – pašreizējais laiks `datetime('now', 'localtime')` |
| `statuss` | TEXT | obligāts; tikai `'jauns'`, `'gatavo'`, `'gatavs'` vai `'izsniegts'` (CHECK); noklusējums `'jauns'` |

### Tabula `pasutijuma_rindas`

Viena rinda = viens ēdiens vienā pasūtījumā.

| Kolonna | Tips | Ierobežojumi |
|---|---|---|
| `id` | INTEGER | primārā atslēga, piešķir automātiski |
| `pasutijuma_id` | INTEGER | obligāts; ārējā atslēga uz `pasutijumi(id)` |
| `ediena_id` | INTEGER | obligāts; ārējā atslēga uz `edieni(id)` |
| `daudzums` | INTEGER | obligāts; no 1 līdz 10 (CHECK) |
| `cena_centi` | INTEGER | obligāts; ēdiena cena **pasūtīšanas brīdī** |

Sākuma dati ir failā `sakuma_dati.sql` (8 ēdieni, 5 pasūtījumi, 10 pasūtījuma rindas).
Šo failu nemaina.

## REST API

Visi pieprasījumi un atbildes ir JSON formātā. Kļūdas gadījumā atbilde ir
`{"kluda": "<paskaidrojums latviski>"}`.

### `GET /api/edieni`

Atgriež ēdienkarti: sarakstu ar ēdieniem, katram `id`, `nosaukums`, `kategorija`, `cena_centi`.
Kārto pēc kategorijas un tad pēc cenas augošā secībā.
Statuss `200`.

### `POST /api/pasutijumi`

Izveido jaunu pasūtījumu. Pieprasījuma piemērs:

```json
{"klients": "Marta", "rindas": [{"ediena_id": 2, "daudzums": 2}, {"ediena_id": 7, "daudzums": 1}]}
```

Pārbaudes:

- `klients` nav tukšs (atstarpes neskaitās) un nav garāks par 40 rakstzīmēm;
- `rindas` ir saraksts ar vismaz vienu rindu;
- katrs `ediena_id` eksistē un ir pieejams;
- katrs `daudzums` ir vesels skaitlis no 1 līdz 10.

Ja pārbaude neizdodas: statuss `400` un `{"kluda": "..."}`.
Ja viss kārtībā: pasūtījumu saglabā ar statusu `jauns`, katrai rindai saglabā ēdiena
pašreizējo cenu, atbild ar statusu `201`:

```json
{"id": 6, "klients": "Marta", "statuss": "jauns", "kopsumma_centi": 1030}
```

### `GET /api/pasutijumi/<id>`

Atgriež vienu pasūtījumu, statuss `200`:

```json
{"id": 3, "klients": "Līga", "statuss": "izsniegts", "izveidots": "2026-12-02 08:05:00",
 "rindas": [{"nosaukums": "Kapučīno", "daudzums": 1, "cena_centi": 300},
            {"nosaukums": "Medus kūka", "daudzums": 1, "cena_centi": 390}],
 "kopsumma_centi": 690}
```

Ja pasūtījuma nav: statuss `404` un `{"kluda": "..."}`.

### `PATCH /api/pasutijumi/<id>`

Maina pasūtījuma statusu. Pieprasījums: `{"statuss": "gatavo"}`.
Atbilde: statuss `200` un pasūtījums tādā pašā formātā kā `GET /api/pasutijumi/<id>`.
Ja statuss nav atļauts: `400`. Ja pasūtījuma nav: `404`.

## Saskarne

Viena lapa `static/index.html`, ko atver adresē `http://127.0.0.1:5000/`.

- Virsraksts: Kafejnīca „Pupiņa”.
- Sadaļa ar `id="edienkarte"`: ēdienkarti ielādē no `GET /api/edieni`, sagrupē pa kategorijām.
  Pie katra ēdiena: nosaukums, cena formātā `2,50 €` un daudzuma lauks (0–10).
- Forma ar `id="pasutijuma-forma"`: klienta vārda lauks, teksts „Kopā: 0,00 €”, kas atjaunojas,
  mainot daudzumus, un poga „Pasūtīt”. Poga nosūta `POST /api/pasutijumi` tikai ar tiem
  ēdieniem, kuru daudzums ir lielāks par 0.
- Pēc veiksmīga pasūtījuma rāda „Pasūtījums Nr. 6 pieņemts. Kopā 10,30 €.” un notīra formu.
  Kļūdas gadījumā sarkanā krāsā rāda servera atbildes `kluda` tekstu.
- Sadaļa ar `id="statuss"`: lauks pasūtījuma numuram un poga „Pārbaudīt”, kas izsauc
  `GET /api/pasutijumi/<id>` un parāda statusu un rindas. Ja pasūtījuma nav, rāda
  „Pasūtījums nav atrasts”.
- Visas summas rāda formātā `12,34 €` (komats, divi cipari aiz komata).
- Lapa ir lietojama arī telefonā (šaurā ekrānā nekas neiziet ārpus malām).
- Tikai HTML, CSS un parasts JavaScript (`fetch`), bez ārējām bibliotēkām.

## Tehniskās prasības (līgums ar testiem)

Šīs prasības vajadzīgas, lai `testi.py` varētu pārbaudīt lietotni.

1. Flask lietotnes objekts failā `app.py` saucas `app`. Palaišana: `python app.py`, adrese
   `http://127.0.0.1:5000`.
2. Datubāzes faila ceļš ir `app.config["KAFEJNICA_DB"]` (noklusējums `kafejnica.db`).
   Ceļu nolasa katru reizi, kad atver savienojumu ar datubāzi.
3. Ja datubāzes fails neeksistē, to izveido, izpildot `shema.sql` un tad `sakuma_dati.sql`.
4. Katrā savienojumā ieslēdz ārējo atslēgu pārbaudi: `PRAGMA foreign_keys = ON`.
5. SQL vaicājumos vērtības nodod kā parametrus (`?`), nekad neliek tās SQL tekstā ar
   virkņu savienošanu.
6. Statiskie faili: `/` atgriež `static/index.html`, `/style.css` un `/app.js` atgriež
   attiecīgos failus no mapes `static`.

## Precizējumi

1. Statusa maiņa. Statuss mainās tikai uz priekšu un tikai par    vienu soli: jauns → gatavo → gatavs → izsniegts. Citāda maiņa (atpakaļ vai pārlecot soli) → 400. Statusa maiņas pieprasījumā jānorāda vārds barista.
2. Viens ēdiens vairākkārt. Ja vienā pasūtījumā viens ēdiens norādīts vairākās rindās, tās apvieno vienā rindā, saskaitot daudzumu. Apvienotajam daudzumam arī jābūt 1–10.
3. Nepieejamie ēdieni. Ēdienkartē (gan GET /api/edieni, gan saskarnē) rāda tikai pieejamos ēdienus (pieejams = 1).
4. Kļūdains pasūtījums. Ja kaut viena rinda ir kļūdaina, neko nesaglabā: ne pasūtījumu, ne tā rindas.


