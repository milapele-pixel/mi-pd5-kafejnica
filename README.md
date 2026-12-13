# Kafejnīca „Pupiņa”

Tīmekļa lietotne kafejnīcas pasūtījumiem. Klients apskata ēdienkarti, veic pasūtījumu un pēc pasūtījuma numura pārbauda tā statusu. Saskarne izmanto HTML, CSS un JavaScript, serveris darbojas ar Python un Flask, un dati glabājas SQLite datubāzē.

## Uzstādīšana un palaišana

Vajadzīgs Python 3 ar Windows Python palaidēju `py`. Atver projekta mapi VS Code un tās PowerShell terminālī izpildi abas komandas.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Pirmā komanda izveido virtuālo vidi, otrā tajā uzstāda Flask. Turpmākās komandas izmanto virtuālās vides Python tieši, tāpēc vide PowerShell nav jāaktivizē.

Palaid serveri ar šo komandu.

```powershell
.\.venv\Scripts\python.exe app.py
```

Atver [kafejnīcas lapu](http://127.0.0.1:5000/) pārlūkā. Kad serverim pirmoreiz vajadzīga datubāze, tas izveido `kafejnica.db` no `shema.sql` un ielādē `sakuma_dati.sql`. Serveri apturi terminālī ar **Ctrl+C**.

## Testi

Lai palaistu visus 26 testus, izmanto šo komandu.

```powershell
.\.venv\Scripts\python.exe testi.py
```

Atsevišķu grupu var palaist, aiz komandas norādot `db`, `sql`, `api` vai `ui`. Šī komanda palaiž tikai API testus.

```powershell
.\.venv\Scripts\python.exe testi.py api
```

Šī komanda izpilda pirmo SQL vaicājumu ar sākuma datiem.

```powershell
.\.venv\Scripts\python.exe palaist_sql.py vaicajumi/v1.sql
```

## Failu struktūra

| Fails vai mape | Saturs |
|---|---|
| `app.py` | Flask serveris, REST API un savienojums ar datubāzi. |
| `static/` | `index.html` satur lapas uzbūvi, `style.css` nosaka izskatu, un `app.js` apstrādā pasūtīšanu un saziņu ar API. |
| `shema.sql`, `sakuma_dati.sql` | SQLite tabulu shēma un sākuma dati. |
| `vaicajumi/` | Trīs SQL vaicājumi pieejamajiem ēdieniem, pasūtījumu kopsummām un populārākajiem ēdieniem. |
| `kafejnica.db` | Lokālā datubāze, ko izveido serveris. Git to ignorē. |
| `testi.py`, `palaist_sql.py` | Automātiskie testi un palīgrīks SQL vaicājumu izpildei. |
| `requirements.txt` | Python atkarību saraksts. |
| `prasibas.md`, `AGENTS.md` | Lietotnes prasības un darba noteikumi MI aģentam. |

## REST API

API pieņem un atgriež JSON datus. Kļūdas atbildē ir lauks `kluda` ar ziņojumu latviski. Cenas un kopsummas API norāda veselos centos.

| Metode un adrese | Darbība | Atbildes kodi |
|---|---|---|
| `GET /api/edieni` | Atgriež pieejamos ēdienus, sakārtotus pēc kategorijas un cenas. | `200` |
| `POST /api/pasutijumi` | Izveido pasūtījumu no laukiem `klients` un `rindas`. Katrā rindā norāda `ediena_id` un `daudzums`. Ja saskarnes nosūtītā vienības cena `cena_centi` ir mainījusies, atgriež aktuālās cenas un jauno kopsummu apstiprināšanai. | `201` izveidots, `400` nederīgi dati, `409` mainījusies cena. |
| `GET /api/pasutijumi/<id>` | Atgriež pasūtījuma statusu, rindas un kopsummu no pasūtīšanas brīdī saglabātajām cenām. | `200` atrasts, `404` nav atrasts. |
| `PATCH /api/pasutijumi/<id>` | Ar lauku `statuss` maina statusu vienu soli uz priekšu secībā `jauns → gatavo → gatavs → izsniegts`. Ja pieprasījumā ir lauks `vards`, tā vērtībai jābūt `barista`. | `200` atjaunināts, `400` nederīgi dati vai pāreja, `404` nav atrasts. |
