SELECT nosaukums, kategorija, cena_centi -- Atlasa ēdiena nosaukumu, kategoriju un cenu centos.
FROM edieni                             -- Nolasa datus no ēdienu tabulas.
WHERE pieejams = 1                      -- Iekļauj tikai pieejamos ēdienus.
ORDER BY kategorija ASC, cena_centi ASC; -- Kārto pēc kategorijas, tad pēc cenas augošā secībā.
