"use strict";

const edienkartesZina = document.querySelector("#edienkartes-zina");
const kategorijuLauks = document.querySelector("#edienu-kategorijas");
const pasutijumaForma = document.querySelector("#pasutijuma-forma");
const klientaLauks = document.querySelector("#klients");
const kopsummasLauks = document.querySelector("#kopsumma");
const pasutitPoga = document.querySelector("#pasutit");
const pasutijumaZina = document.querySelector("#pasutijuma-zina");
const statusaForma = document.querySelector("#statusa-forma");
const numuraLauks = document.querySelector("#pasutijuma-numurs");
const parbauditPoga = document.querySelector("#parbaudit");
const statusaRezultats = document.querySelector("#statusa-rezultats");
const edieni = new Map();
const kategorijuNosaukumi = {
    deserts: "Deserti",
    dzēriens: "Dzērieni",
    ēdiens: "Ēdieni",
};
const savienojumaKluda = "Savienojuma kļūda. Mēģini vēlreiz.";

function eiro(centi) {
    return (centi / 100).toFixed(2).replace(".", ",") + " €";
}

function elements(tags, teksts, klase = "") {
    const mezgls = document.createElement(tags);
    mezgls.className = klase;
    mezgls.textContent = teksts;
    return mezgls;
}

function raditZinu(lauks, teksts, klase = "") {
    lauks.textContent = teksts;
    lauks.classList.toggle("kluda", klase === "kluda");
    lauks.classList.toggle("veiksme", klase === "veiksme");
}

function atlasitRindas() {
    const rindas = [];
    for (const [id, ediens] of edieni) {
        const daudzums = ediens.daudzums.valueAsNumber;
        if (daudzums > 0) {
            rindas.push({ ediena_id: id, daudzums, cena_centi: ediens.cenaCenti });
        }
    }
    return rindas;
}

function atjaunotKopsummu() {
    const centi = atlasitRindas().reduce(
        (summa, rinda) => summa + rinda.daudzums * rinda.cena_centi, 0
    );
    kopsummasLauks.textContent = "Kopā: " + eiro(centi);
}

function pievienotEdienu(saraksts, ediens) {
    const rinda = elements("li", "", "ediens");
    const daudzumaId = "daudzums-" + ediens.id;
    const nosaukums = elements("label", ediens.nosaukums);
    nosaukums.htmlFor = daudzumaId;
    const cena = elements("span", eiro(ediens.cena_centi), "cena");

    const daudzums = document.createElement("input");
    daudzums.id = daudzumaId;
    daudzums.type = "number";
    daudzums.min = "0";
    daudzums.max = "10";
    daudzums.step = "1";
    daudzums.defaultValue = "0";
    daudzums.inputMode = "numeric";
    daudzums.setAttribute("form", pasutijumaForma.id);
    daudzums.setAttribute("aria-label", ediens.nosaukums + " — daudzums");
    daudzums.addEventListener("input", atjaunotKopsummu);

    rinda.append(nosaukums, cena, daudzums);
    saraksts.append(rinda);
    edieni.set(ediens.id, { cenaCenti: ediens.cena_centi, cena, daudzums });
}

async function ieladetEdienkarti() {
    try {
        const atbilde = await fetch("/api/edieni");
        const dati = await atbilde.json();
        if (!atbilde.ok) {
            raditZinu(edienkartesZina, dati.kluda, "kluda");
            return;
        }

        const kategorijas = new Map();
        for (const ediens of dati) {
            if (!kategorijas.has(ediens.kategorija)) {
                const grupa = elements("section", "", "kategorija");
                const virsraksts = kategorijuNosaukumi[ediens.kategorija] ?? ediens.kategorija;
                const saraksts = elements("ul", "", "edienu-saraksts");
                grupa.append(elements("h3", virsraksts), saraksts);
                kategorijuLauks.append(grupa);
                kategorijas.set(ediens.kategorija, saraksts);
            }
            pievienotEdienu(kategorijas.get(ediens.kategorija), ediens);
        }
        raditZinu(edienkartesZina, dati.length ? "" : "Pašlaik ēdienkartē nav pieejamu ēdienu.");
        pasutitPoga.disabled = dati.length === 0;
    } catch {
        raditZinu(edienkartesZina, savienojumaKluda, "kluda");
    }
}

function atjaunotCenas(rindas) {
    for (const rinda of rindas) {
        const ediens = edieni.get(rinda.ediena_id);
        ediens.cenaCenti = rinda.cena_centi;
        ediens.cena.textContent = eiro(rinda.cena_centi);
    }
    atjaunotKopsummu();
}

pasutijumaForma.addEventListener("submit", async (notikums) => {
    notikums.preventDefault();
    if (pasutitPoga.disabled) {
        return;
    }

    const klients = klientaLauks.value;
    let rindas = atlasitRindas();
    pasutitPoga.disabled = true;
    klientaLauks.readOnly = true;
    for (const ediens of edieni.values()) {
        ediens.daudzums.readOnly = true;
    }
    raditZinu(pasutijumaZina, "");

    try {
        while (true) {
            const atbilde = await fetch("/api/pasutijumi", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ klients, rindas }),
            });
            const dati = await atbilde.json();
            if (atbilde.status === 409) {
                atjaunotCenas(dati.rindas);
                const zina = dati.kluda + "\nJaunā kopsumma: " + eiro(dati.kopsumma_centi) + ".";
                if (!window.confirm(zina)) {
                    raditZinu(pasutijumaZina, dati.kluda, "kluda");
                    return;
                }
                rindas = dati.rindas;
                continue;
            }

            if (!atbilde.ok) {
                raditZinu(pasutijumaZina, dati.kluda, "kluda");
                return;
            }

            pasutijumaForma.reset();
            atjaunotKopsummu();
            raditZinu(
                pasutijumaZina,
                "Pasūtījums Nr. " + dati.id + " pieņemts. Kopā " + eiro(dati.kopsumma_centi) + ".",
                "veiksme"
            );
            return;
        }
    } catch {
        raditZinu(
            pasutijumaZina,
            "Savienojuma kļūda. Neizdevās saņemt pasūtījuma apstiprinājumu.",
            "kluda"
        );
    } finally {
        pasutitPoga.disabled = false;
        klientaLauks.readOnly = false;
        for (const ediens of edieni.values()) {
            ediens.daudzums.readOnly = false;
        }
    }
});

statusaForma.addEventListener("submit", async (notikums) => {
    notikums.preventDefault();
    if (parbauditPoga.disabled) {
        return;
    }

    const numurs = numuraLauks.value.trim();
    if (!/^\d+$/.test(numurs) || /^0+$/.test(numurs)) {
        raditZinu(statusaRezultats, "Ievadi derīgu pasūtījuma numuru.", "kluda");
        return;
    }

    parbauditPoga.disabled = true;
    raditZinu(statusaRezultats, "");
    try {
        const atbilde = await fetch("/api/pasutijumi/" + numurs);
        if (atbilde.status === 404) {
            raditZinu(statusaRezultats, "Pasūtījums nav atrasts", "kluda");
            return;
        }

        const dati = await atbilde.json();
        if (!atbilde.ok) {
            raditZinu(statusaRezultats, dati.kluda, "kluda");
            return;
        }

        const saraksts = elements("ul", "");
        for (const rinda of dati.rindas) {
            saraksts.append(elements(
                "li", rinda.nosaukums + " · " + rinda.daudzums + " × " + eiro(rinda.cena_centi)
            ));
        }
        statusaRezultats.replaceChildren(
            elements("p", "Statuss: " + dati.statuss),
            saraksts,
            elements("p", "Kopā: " + eiro(dati.kopsumma_centi))
        );
    } catch {
        raditZinu(statusaRezultats, savienojumaKluda, "kluda");
    } finally {
        parbauditPoga.disabled = false;
    }
});

ieladetEdienkarti();
