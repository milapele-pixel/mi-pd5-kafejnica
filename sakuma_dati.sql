-- Kafejnīcas „Pupiņa” sākuma dati. ŠO FAILU NEMAINĪT.
-- Izpilda pēc shema.sql. Testi un uzdevumu gaidāmie rezultāti balstās uz šiem datiem.

INSERT INTO edieni (id, nosaukums, kategorija, cena_centi, pieejams) VALUES
  (1, 'Kafija',               'dzēriens', 250, 1),
  (2, 'Kapučīno',             'dzēriens', 320, 1),
  (3, 'Zāļu tēja',            'dzēriens', 200, 1),
  (4, 'Kruasāns',             'ēdiens',   280, 1),
  (5, 'Sviestmaize ar lasi',  'ēdiens',   590, 1),
  (6, 'Dienas zupa',          'ēdiens',   450, 0),
  (7, 'Medus kūka',           'deserts',  390, 1),
  (8, 'Biezpiena plātsmaize', 'deserts',  220, 1);

INSERT INTO pasutijumi (id, klients, izveidots, statuss) VALUES
  (1, 'Anna',    '2026-12-01 09:15:00', 'izsniegts'),
  (2, 'Jānis',   '2026-12-01 12:40:00', 'izsniegts'),
  (3, 'Līga',    '2026-12-02 08:05:00', 'izsniegts'),
  (4, 'Anna',    '2026-12-02 10:30:00', 'gatavs'),
  (5, 'Pēteris', '2026-12-02 11:00:00', 'jauns');

-- cena_centi ir cena pasūtīšanas brīdī. 3. pasūtījumā kapučīno vēl maksāja 300 centu.
INSERT INTO pasutijuma_rindas (id, pasutijuma_id, ediena_id, daudzums, cena_centi) VALUES
  (1,  1, 1, 2, 250),
  (2,  1, 4, 1, 280),
  (3,  2, 6, 1, 450),
  (4,  2, 3, 1, 200),
  (5,  3, 2, 1, 300),
  (6,  3, 7, 1, 390),
  (7,  4, 1, 1, 250),
  (8,  4, 8, 2, 220),
  (9,  5, 5, 1, 590),
  (10, 5, 2, 2, 320);
