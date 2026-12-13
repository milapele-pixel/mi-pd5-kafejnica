SELECT edieni.nosaukums, SUM(pasutijuma_rindas.daudzums) AS pardots -- Parāda ēdiena nosaukumu un kopējo pārdoto vienību skaitu.
FROM edieni                             -- Nolasa ēdienus un to nosaukumus.
JOIN pasutijuma_rindas                  -- Pievieno pasūtījumu rindas ar pārdotajiem daudzumiem.
    ON pasutijuma_rindas.ediena_id = edieni.id -- Sasaista katru rindu ar tās ēdienu.
GROUP BY edieni.id, edieni.nosaukums     -- Saskaita daudzumus atsevišķi katram ēdienam.
ORDER BY pardots DESC, edieni.nosaukums ASC -- Lielāko skaitu rāda vispirms, vienādos kārto pēc nosaukuma.
LIMIT 3;                                -- Atgriež ne vairāk kā trīs ēdienus.
