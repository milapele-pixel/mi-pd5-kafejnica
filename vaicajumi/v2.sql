SELECT pasutijumi.id, pasutijumi.klients, -- Atlasa pasūtījuma numuru un klienta vārdu.
       COALESCE(SUM(pasutijuma_rindas.daudzums * pasutijuma_rindas.cena_centi), 0) AS kopsumma_centi -- Saskaita rindu summas ar pasūtīšanas brīža cenām vai rāda 0, ja rindu nav.
FROM pasutijumi                          -- Sāk ar visiem pasūtījumiem.
LEFT JOIN pasutijuma_rindas              -- Pievieno rindas un iekļauj arī pasūtījumus bez rindām.
    ON pasutijuma_rindas.pasutijuma_id = pasutijumi.id -- Piesaista rindas atbilstošajam pasūtījumam pēc numura.
GROUP BY pasutijumi.id, pasutijumi.klients -- Aprēķina vienu kopsummu katram pasūtījumam.
ORDER BY pasutijumi.id ASC;               -- Kārto pēc pasūtījuma numura augošā secībā.
