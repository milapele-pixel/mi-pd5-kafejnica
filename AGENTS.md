# Norādījumi MI aģentam

Šis ir mācību projekts studentam bez programmēšanas pieredzes. Students vada darbu,
tu izpildi uzdevumus un paskaidro tos vienkāršā valodā.

## Projekts

Kafejnīcas pasūtījumu tīmekļa lietotne. Visas prasības ir failā `prasibas.md`.
Ja prasībās kaut kas nav skaidrs, **jautā studentam**, nevis izdomā pats.

## Tehnoloģijas

- Saskarne: HTML, CSS, parasts JavaScript (`fetch`). Bez ietvariem un ārējām bibliotēkām.
- Serveris: Python 3 un Flask (vienīgā ārējā bibliotēka, skat. `requirements.txt`).
- Datu bāze: SQLite ar Python iebūvēto moduli `sqlite3`.

## Noteikumi

1. Nekad nemaini un nedzēs failus `testi.py`, `sakuma_dati.sql`, `palaist_sql.py` un `AGENTS.md`.
   Ja tests neizdodas, labo lietotnes kodu, nevis testu.
2. Maini tikai tos failus, kurus students nosauc uzdevumā. Ja jāmaina vēl kāds fails,
   vispirms pajautā.
3. Ja students prasa plānu vai paskaidrojumu, neraksti kodu un nemaini failus.
4. Pirms komandas palaišanas pasaki, ko tā darīs. Neinstalē citas bibliotēkas, izņemot Flask.
5. Neveido Git commit un neizpildi `git push`. To dara students.
6. Koda komentārus un lietotāja redzamos tekstus raksti latviski.
   Tabulu, kolonnu, funkciju un mainīgo nosaukumi ir bez garumzīmēm, kā `prasibas.md`.
7. SQL vaicājumos vērtības vienmēr nodod kā parametrus (`?`).
8. Pēc katra uzdevuma īsi uzraksti: kurus failus mainīji, ko tie dara un kā students to var pārbaudīt.

## Pārbaude

- Visi testi: `python testi.py`
- Tikai viena grupa: `python testi.py db`, `python testi.py sql`, `python testi.py api`, `python testi.py ui`
- SQL vaicājuma izpilde ar sākuma datiem: `python palaist_sql.py vaicajumi/v1.sql`
- Lietotnes palaišana: `python app.py`, pēc tam pārlūkā `http://127.0.0.1:5000`
