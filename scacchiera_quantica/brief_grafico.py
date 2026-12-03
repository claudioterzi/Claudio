#!/usr/bin/env python3
"""Brief grafico di «Impollina — Edizione Neon» per un'altra IA.

Raccoglie in un solo documento i dati del gioco (carte, territori, regole,
esempio) e la direzione visiva cyberpunk, così che un'altra IA o un grafico
possa rifare il gioco con una qualità grafica migliore senza cambiarne il
contenuto. Le carte vengono dall'atlante: il brief resta allineato al mazzo.

Uso:
    python3 brief_grafico.py                  # aggiorna BRIEF_GRAFICO_IMPOLLINA_CYBERPUNK.md
    python3 brief_grafico.py --json dati.json # dati in JSON
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from . import gioco
    from . import scacchiera as sq
except ImportError:  # eseguito come script dalla sua cartella
    import gioco
    import scacchiera as sq

BRIEF = sq.ROOT / "BRIEF_GRAFICO_IMPOLLINA_CYBERPUNK.md"

PALETTE = [
    ("Fondo", "Notte", "#07070D"),
    ("Pannelli e testo delle carte", "Asfalto", "#13131F"),
    ("Linee e cornici", "Cromo", "#3A3A52"),
    ("Testo principale", "Luce", "#F4F4FA"),
    ("Testo secondario", "Nebbia", "#A7A9BE"),
]

# famiglia -> colore, hex, icona, motivo della finestra illustrata
FAMIGLIE_NEON = {
    "arti": ("Magenta", "#FF2A6D", "prisma che scompone un raggio", "onde sonore e pennellate di luce"),
    "quotidiano": ("Ambra", "#FFC400", "tazza fumante", "insegne di bottega, vapore, trame di tessuto"),
    "pensiero": ("Viola", "#A64DFF", "occhio con iride a spirale", "pagine sospese, biblioteche olografiche"),
    "tecnologie": ("Verde neon", "#39FF88", "chip con otto piedini", "tracce di circuito, griglie, piccoli droni"),
    "concetti": ("Olografico", "#F2F0FF", "tre nodi collegati", "costellazioni di punti e linee iridescenti"),
    "scienze": ("Ciano", "#00E5FF", "molecola esagonale", "lenti, orbite, strumenti di misura"),
}

GLIFI = {
    "musica": "forma d'onda", "moda": "ago e filo", "filosofia": "due profili che si guardano",
    "realtà virtuale": "visore", "teatro": "sipario aperto", "intelligenza artificiale": "fumetto con scintilla",
    "pittura": "pennello", "architettura": "arco", "cucina": "cucchiaio di legno", "memoria": "fotografia istantanea",
    "letteratura": "libro aperto", "simulazione": "cubo in fil di ferro", "educazione": "lavagna",
    "gioco": "dado", "arte": "cornice vuota", "possibilità": "sentiero che si biforca", "storia": "clessidra",
    "astronomia": "pianeta con anello", "ecologia": "foglia", "comunità": "cerchio di mani",
    "scienza dei dati": "istogramma", "robotica": "braccio meccanico",
}

# territorio -> posizione, distretto, colore, simbolo, illustrazione
DISTRETTI = {
    "GENESI": ("in alto a sinistra", "La Fonderia", "#FFD23F", "scintilla",
               "fonderia verticale da cui cadono semi di luce chiusi in capsule"),
    "CONVERGENZA": ("in alto al centro", "L'Incrocio", "#2BD97C", "due frecce che si incrociano",
                    "strade sopraelevate dove scie di luce di colori diversi si intrecciano"),
    "CANTIERE": ("in alto a destra", "Il Cantiere", "#FF8A1F", "chiave inglese",
                 "impalcature, banchi da lavoro, piccoli droni che portano materiali, persone che costruiscono"),
    "NON NECESSARIO": ("in basso a sinistra", "Il Giardino Inutile", "#FF7AC8", "farfalla",
                       "giardino pensile su un tetto, fiori luminosi, farfalle olografiche, un'altalena"),
    "CONTROCAMPO": ("in basso al centro", "Lo Specchio", "#FF3355", "punto interrogativo spezzato",
                    "muro di specchi incrinati, riflessi invertiti, glitch rosso"),
    "PRESENZA": ("in basso a destra", "La Stanza Quieta", "#F2E3C6", "cerchio vuoto",
                 "stanza al riparo dalla pioggia, una lampada calda, due sedie, neon lontani e sfocati oltre la finestra"),
}

FONT = [
    ("Titoli, nomi dei territori, logo", "Chakra Petch", "600 e 700"),
    ("Etichette: campo, codice, pallini", "JetBrains Mono", "500 e 700"),
    ("Testo delle carte e del regolamento", "Atkinson Hyperlegible", "400 e 700"),
]

SUFFISSO_PROMPT = ("original artwork, no text, no letters, no logos, no recognizable characters or brands, "
                   "no weapons, hopeful cyberpunk, clean composition for print")


def stampato(c: dict, tipo: str) -> str:
    if tipo == "materia":
        return c["testo"][:1].upper() + c["testo"][1:]
    return "…" + c["testo"]


def carte(atlas: sq.Atlas) -> dict[str, list[dict]]:
    d = gioco.deck(atlas)
    out = {}
    for tipo, sigla in (("materia", "MAT"), ("meccanismo", "MEC")):
        lista = d["materie"] if tipo == "materia" else d["meccanismi"]
        out[tipo] = [{"codice": f"{sigla}-{i:02d}", "campo": c["campo"], "famiglia": c["famiglia"],
                      "testo": c["testo"], "testo_stampato": stampato(c, tipo), "pallini": c["pallini"]}
                     for i, c in enumerate(lista, 1)]
    out["controcampo"] = [{"codice": f"DOM-{i:02d}", "testo": q} for i, q in enumerate(d["controcampo"], 1)]
    return out


def campi_per_famiglia(atlas: sq.Atlas) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {f: [] for f in FAMIGLIE_NEON}
    for campo, spec in atlas.campi.items():
        out[spec["famiglia"]].append(campo)
    return out


def dati(atlas: sq.Atlas) -> dict:
    return {
        "gioco": {"nome": "Impollina — Edizione Neon", "giocatori": "3-6", "durata_minuti": "30-45",
                  "eta": "10+", "modalita": "cooperativo", "lingua": "it", "ideazione": "Claudio Terzi",
                  "fonte_delle_carte": "scacchiera_quantica/atlante.json"},
        "stile": {
            "palette": [{"ruolo": r, "nome": n, "hex": h} for r, n, h in PALETTE],
            "famiglie": [{"famiglia": f, "colore": c, "hex": h, "icona": i, "motivo": m,
                          "campi": campi_per_famiglia(atlas)[f]} for f, (c, h, i, m) in FAMIGLIE_NEON.items()],
            "glifi_dei_campi": GLIFI,
            "font": [{"uso": u, "famiglia": f, "pesi": p} for u, f, p in FONT],
        },
        "territori": [{"nome": t, "posizione": p, "distretto": d, "hex": h, "simbolo": s, "illustrazione": il,
                       "frase": gioco.TERRITORI[t]} for t, (p, d, h, s, il) in DISTRETTI.items()],
        "componenti": {"carta_mm": [63, 88], "abbondanza_mm": 3, "sicurezza_mm": 4, "raggio_angoli_mm": 3,
                       "carta_px_300dpi_con_abbondanza": [815, 1110], "tabellone_mm": [594, 420],
                       "regolamento": "A4 fronte e retro"},
        "carte": carte(atlas),
        "esempio": [{"territorio": t, "materia": m, "campo_materia": cm, "meccanismo": k, "campo_meccanismo": ck}
                    for t, coppie in gioco.ESEMPIO.items() for cm, m, ck, k in coppie]
                   + [{"territorio": "CONTROCAMPO", "domanda": gioco.DOMANDA_ESEMPIO}],
    }


def tabella(intestazioni: list[str], righe: list[list]) -> str:
    out = ["| " + " | ".join(intestazioni) + " |", "|" + "---|" * len(intestazioni)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in righe]
    return "\n".join(out)


def brief(atlas: sq.Atlas) -> str:
    d = dati(atlas)
    c = d["carte"]
    famiglie = tabella(["Famiglia", "Colore", "Hex", "Icona", "Motivo nella finestra illustrata", "Campi"],
                       [[f["famiglia"], f["colore"], f"`{f['hex']}`", f["icona"], f["motivo"], ", ".join(f["campi"])]
                        for f in d["stile"]["famiglie"]])
    palette = tabella(["Ruolo", "Nome", "Hex"], [[r, n, f"`{h}`"] for r, n, h in PALETTE])
    font = tabella(["Uso", "Font (Google Fonts, licenza OFL)", "Pesi"], [list(x) for x in FONT])
    distretti = tabella(["Posizione", "Territorio (da stampare)", "Distretto", "Colore", "Simbolo", "Frase da stampare"],
                        [[t["posizione"], t["nome"], t["distretto"], f"`{t['hex']}`", t["simbolo"], t["frase"]]
                         for t in d["territori"]])
    glifi = tabella(["Campo", "Famiglia", "Glifo"], [[k, atlas.famiglia(k), v] for k, v in GLIFI.items()])
    materie = tabella(["Codice", "Campo", "Famiglia", "Testo stampato", "Pallini"],
                      [[x["codice"], x["campo"], x["famiglia"], x["testo_stampato"], x["pallini"]] for x in c["materia"]])
    meccanismi = tabella(["Codice", "Campo", "Famiglia", "Testo stampato", "Pallini"],
                         [[x["codice"], x["campo"], x["famiglia"], x["testo_stampato"], x["pallini"]]
                          for x in c["meccanismo"]])
    domande = tabella(["Codice", "Domanda"], [[x["codice"], x["testo"]] for x in c["controcampo"]])
    esempio = "\n".join(
        f"- {e['territorio']}: «{e['materia'][:1].upper() + e['materia'][1:]}» ({e['campo_materia']}) + "
        f"«…{e['meccanismo']}» ({e['campo_meccanismo']})" if "materia" in e else
        f"- {e['territorio']}: la carta domanda «{e['domanda']}»" for e in d["esempio"])
    prompt_distretti = "\n".join(
        f"- **{t['nome']} — {t['distretto']}**: `{PROMPT_DISTRETTI[t['nome']]}, {SUFFISSO_PROMPT}`" for t in d["territori"])
    prompt_famiglie = "\n".join(
        f"- **{f['famiglia']}** (`{f['hex']}`): `seamless dark pattern for a card illustration window, {PROMPT_MOTIVI[f['famiglia']]}, "
        f"neon {f['hex']} glow on near-black #13131F, {SUFFISSO_PROMPT}`" for f in d["stile"]["famiglie"])
    return TEMPLATE.format(
        n_mat=len(c["materia"]), n_mec=len(c["meccanismo"]), n_dom=len(c["controcampo"]),
        n_tot=len(c["materia"]) + len(c["meccanismo"]) + len(c["controcampo"]), n_campi=len(atlas.campi),
        palette=palette, famiglie=famiglie, font=font, distretti=distretti, glifi=glifi, materie=materie,
        meccanismi=meccanismi, domande=domande, esempio=esempio, suffisso=SUFFISSO_PROMPT,
        prompt_distretti=prompt_distretti, prompt_famiglie=prompt_famiglie)


PROMPT_DISTRETTI = {
    "GENESI": "Illustrated district of a rainy night city seen from above at a slight angle: a tall vertical foundry "
              "dropping glowing seed-like capsules of light into baskets, amber #FFD23F neon, wet reflective ground",
    "CONVERGENZA": "Elevated city crossroads at night where ribbons of light in many colours braid together into "
                   "one knot, green #2BD97C neon dominant, rain, reflections",
    "CANTIERE": "Friendly night construction site: scaffolding, open workbenches, small delivery drones carrying parts, "
                "a few people building together, orange #FF8A1F work lights",
    "NON NECESSARIO": "Rooftop garden above a neon city: glowing flowers, holographic butterflies, an empty swing, "
                      "pink #FF7AC8 light, playful and useless on purpose",
    "CONTROCAMPO": "Wall of cracked mirrors in a narrow alley, reflections inverted and slightly glitched, red #FF3355 "
                   "neon, chromatic aberration, mysterious but not threatening",
    "PRESENZA": "Quiet small room sheltered from the rain: one warm lamp, two empty chairs facing each other, "
                "blurred distant neon through a wet window, no neon inside, warm cream #F2E3C6 light, calm",
}

PROMPT_MOTIVI = {
    "arti": "flowing sound waves and brushstrokes made of light",
    "quotidiano": "shop sign silhouettes, rising steam, woven fabric texture",
    "pensiero": "floating pages and spiral library shelves",
    "tecnologie": "circuit traces, grids and tiny drones",
    "concetti": "constellations of dots linked by thin iridescent lines",
    "scienze": "lenses, orbits and measuring instruments drawn as thin lines",
}

TEMPLATE = """# Impollina — Edizione Neon · Brief grafico

Questo documento contiene tutto ciò che serve per realizzare la versione grafica
definitiva del gioco da tavolo cooperativo **Impollina**, con uno stile
cyberpunk. Regole, numeri e testi delle carte sono definitivi; la grafica è da
realizzare. I dati delle carte vengono dall'atlante della Scacchiera Quantica
({n_campi} campi). Lo stesso contenuto esiste in JSON (`brief_grafico.py --json`).

## 0. Istruzioni per l'IA che riceve questo brief

Sei direttrice o direttore artistico e impaginatore di un gioco da tavolo.

1. Non cambiare regole, numeri o testi. Se trovi un errore, segnalalo a parte senza correggerlo.
2. I testi stampati sono in italiano, esattamente come scritti qui.
3. Disegna un'arte originale: nessun personaggio, marchio, logo, franchise o stile
   riconoscibile di un artista. Niente armi, sangue o sessualizzazione: il gioco è per chi ha almeno 10 anni.
4. Le immagini generate non contengono lettere. Titoli, testi delle carte e regole si
   impaginano dopo, con i font indicati.
5. Il colore non è mai l'unico segnale: ogni famiglia ha un'icona, ogni territorio un
   simbolo, i pallini hanno anche il numero. In bianco e nero tutto deve restare riconoscibile.
6. Se non puoi fare tutto, segui quest'ordine:
   1. una tavola di stile con sei carte Materia (una per famiglia), una Meccanismo, una Controcampo e i tre dorsi;
   2. il tabellone;
   3. il mazzo completo;
   4. il regolamento;
   5. la scatola.
7. Consegna PDF stampabili o file vettoriali. In alternativa, HTML e CSS che usino i dati del paragrafo 9.

## 1. Il gioco in breve

- **Nome:** Impollina — Edizione Neon.
- **Sottotitolo:** «Nella città che non dorme, le idee si incrociano.»
- Cooperativo, da 3 a 6 giocatori, 30–45 minuti, dai 10 anni.
- **Componenti:** {n_tot} carte ({n_mat} Materia, {n_mec} Meccanismo, {n_dom} Controcampo), un tabellone con sei territori e un regolamento.
- **Meccanica:** una Materia (ciò che un campo produce) e un Meccanismo (ciò che un
  altro campo ha scoperto) formano un'invenzione, letta ad alta voce. Il tavolo la colloca in un territorio.
- **Ideazione:** Claudio Terzi. Il gioco nasce dalla Scacchiera Quantica, un laboratorio dell'immaginazione.

## 2. Direzione visiva: cyberpunk luminoso

**Atmosfera.** Una città di notte, dopo la pioggia: neon riflessi sull'asfalto
bagnato, insegne olografiche, cavi, mercati notturni, giardini sui tetti. È un
cyberpunk abitato e cooperativo: la tecnologia è nelle mani delle persone, e le strade
sono piene di gente che costruisce insieme. Niente distopia cupa, niente violenza.

**Parole chiave:** neon, pioggia, riflessi, ologrammi, circuiti, vetro, cromo, scanline, glitch leggero.

**Regola della leggibilità.** Bagliori, glitch e texture stanno su cornici, fondi e
illustrazioni. Il testo sta sempre su un pannello pieno, senza effetti dietro.

| Sì | No |
|---|---|
| bagliore sottile nel colore della famiglia | bagliore dietro il testo |
| glitch solo nel distretto Controcampo e sulle carte domanda | glitch ovunque |
| contrasto alto, testo chiaro su pannello scuro | testo neon sottile su fondo scuro |
| persone in piccolo, di spalle o in silhouette, mentre collaborano | volti in primo piano, armi, soldati |
| PRESENZA calda e senza neon | PRESENZA con lo stesso stile degli altri distretti |

### Palette di base

{palette}

**Bagliore:** lo stesso colore dell'elemento, al 40% di opacità. Su schermo il raggio è
di 6–12 px; in stampa è un alone di 1–2 mm.

### Famiglie

Le carte hanno il colore della famiglia del loro campo.

{famiglie}

### Glifi dei campi

Servono 22 glifi a linea singola, uno per campo, da mettere nella finestra
illustrata insieme al motivo della famiglia. Il glifo usa lo stesso spessore di tratto dell'icona di famiglia.

{glifi}

### Tipografia

{font}

**Corpi del testo:**
- testo delle carte: 10–11 pt;
- etichetta del campo: 7 pt, maiuscolo;
- regolamento: 10,5 pt, interlinea 1,4;
- nomi dei territori sul tabellone: 28–36 pt.

## 3. Tabellone: la mappa di Neo-Agorà

**Formato:** A2 orizzontale (594 × 420 mm), piegato in quattro.

**Fascia superiore** (40 mm): il logo IMPOLLINA in Chakra Petch e la legenda delle sei
famiglie, con colore, icona e nome.

**Distretti.** Sotto la fascia c'è una vista dall'alto di una città notturna, divisa in
sei distretti su una griglia 3 × 2. Ogni distretto ha:
- il nome del territorio;
- il nome del distretto;
- il simbolo;
- la frase;
- un'area per le coppie di carte, di almeno 140 × 95 mm, segnata da un riquadro luminoso tratteggiato.

{distretti}

**Contrasti voluti tra i distretti:**
- **Controcampo** è l'unico distretto con colori invertiti e glitch.
- **Presenza** è l'unico senza neon: luce calda di lampada su fondo `#1A1612`. Si usa
  solo a fine partita e non dà punti.

**Genesi** ospita i tre mazzi coperti: disegnare tre sagome di carta come segnaposto.

## 4. Carte

### Formato

- Formato poker: 63 × 88 mm.
- Angoli arrotondati: raggio 3 mm.
- Abbondanza: 3 mm per lato, quindi file di 69 × 94 mm (815 × 1110 px a 300 dpi).
- Margine di sicurezza: 4 mm.

### Carta Materia e carta Meccanismo

Le misure partono dal bordo superiore della carta finita.

| Zona | Altezza | Contenuto |
|---|---|---|
| Intestazione | 0–11 mm | banda nel colore della famiglia, con testo `#07070D`. A sinistra il campo (JetBrains Mono 7 pt, maiuscolo). A destra «MATERIA» o «MECCANISMO» e il codice della carta |
| Finestra | 11–41 mm | motivo della famiglia e glifo del campo, con cornice neon di 0,5 mm |
| Testo | 41–78 mm | pannello pieno `#13131F` con il testo stampato in Atkinson Hyperlegible 700, 10–11 pt, colore `#F4F4FA` |
| Piede | 78–88 mm | a sinistra icona e nome della famiglia; a destra tre segmenti LED (accesi quanti sono i pallini) e il numero, per esempio «2/3» |

**Materia e Meccanismo a confronto:**
- **Materia:** la finestra mostra un oggetto e la cornice è continua.
- **Meccanismo:** la finestra mostra un processo (frecce, tracce di circuito) e la cornice è tratteggiata come una pista di circuito.
- **Testo del Meccanismo:** inizia con «…», perché si legge dopo la Materia: «Tessuti» + «…che generano composizioni sonore attraverso il movimento».

**Pallini:**
- **Materia:** quanto è difficile procurarsi o realizzare la materia.
- **Meccanismo:** quanto è complesso il meccanismo.

### Carta Controcampo

- Non ha finestra illustrata.
- Cornice rossa `#FF3355` con interruzioni glitch.
- Nella parte alta, un grande «?» spezzato occupa il 40% dell'altezza.
- La domanda è in Atkinson Hyperlegible 400, 11–12 pt, su pannello pieno.

### Dorsi

| Mazzo | Dorso |
|---|---|
| Materia | griglia esagonale ciano `#00E5FF` su Notte; al centro un esagono con la parola MATERIA |
| Meccanismo | tracce di circuito magenta `#FF2A6D` su Notte; al centro un ingranaggio con la parola MECCANISMO |
| Controcampo | fasce di rumore glitch rosso `#FF3355`; al centro un grande «?» e la parola CONTROCAMPO |

## 5. Regolamento (testo da impaginare)

**Formato:** A4, fronte e retro.
- Fronte: Preparazione e Il turno.
- Retro: Incontro, Regola del cantiere, Vittoria, Fine della partita, Dopo la partita.

**Versioni:**
- fondo Notte con testo Luce;
- versione chiara (fondo bianco, testo `#13131F`) per le stampanti di casa.

### Preparazione

Mescolate tre mazzi separati (Materia, Meccanismo, Controcampo) e metteteli su Genesi.
Ognuno pesca 3 Materie e 3 Meccanismi. Inizia chi ha inventato qualcosa più di recente.

### Il turno

1. **Componi.** Gioca una Materia e un Meccanismo di campi diversi e leggi l'invenzione ad alta voce: «Tessuti» + «…che generano composizioni sonore attraverso il movimento».
2. **Racconta.** In 30 secondi: che cos'è, per chi è, dove la useresti.
3. **Controcampo.** Chi siede alla tua sinistra pesca una carta Controcampo e te la legge. Hai un minuto per rispondere.
4. **Il tavolo sceglie.** Al tre gli altri indicano insieme un territorio: Cantiere, Convergenza o Non necessario. Decide la maggioranza; in parità decidi tu. Prima del voto, chi ha letto la domanda dice se ha avuto una risposta: se no, l'invenzione va in Controcampo e non si vota.
5. **Pesca** fino a tornare a 3 Materie e 3 Meccanismi.

### Incontro

Invece di comporre, puoi riaprire un'invenzione in Convergenza: prendine una carta e
uniscila a una carta della tua mano di tipo opposto e di campo diverso. La carta rimasta
sola torna in fondo al suo mazzo. Poi prosegui da «Racconta».

### Regola del cantiere

Un'invenzione votata per il Cantiere ci entra solo se i pallini delle due carte sommano al massimo 4.
Con più pallini il tavolo deve descriverne, in una frase, una versione semplice e senza
tecnologia; se non ci riesce, l'invenzione va in Convergenza.

### Si vince insieme se, alla fine

- nel Cantiere ci sono tante invenzioni quanti giocatori;
- nel Non necessario ce n'è almeno una;
- sul tabellone compaiono tutte e sei le famiglie di colore.

Altrimenti la Scacchiera ha confermato sé stessa: rimescolate e rigiocate.

### Fine della partita

Dopo 4 giri completi, o prima se finisce il mazzo Materia o Meccanismo. Il mazzo
Controcampo non chiude la partita: quando finisce, rimescolate le domande già lette.
Prima si controlla la vittoria. Poi ognuno sceglie un'invenzione da qualunque territorio,
la posa in Presenza e dice perché ci tornerebbe. Non vale niente, ed è il momento più importante.

### Dopo la partita

Le invenzioni del Cantiere possono diventare un esperimento vero: sceglietene una e
provatela per 7 giorni con 3 persone.

## 6. Esempio di partita per il regolamento e per la foto della scatola

Una partita a tre giocatori, a metà. Sul tabellone:

{esempio}

Ci sono due invenzioni nel Cantiere (ne serve una per giocatore) e una nel Non necessario.
Tutte e sei le famiglie sono già sul tabellone.

## 7. Prompt per i generatori di immagini

I prompt sono in inglese perché i generatori rendono meglio. Le immagini non devono
contenere testo. Ogni prompt termina con: `{suffisso}`.

### Tabellone completo, formato 3:2

`Top-down illustrated map of a rain-soaked night city divided into six districts in a 3 by 2 grid: a vertical foundry dropping glowing seed capsules (amber), an elevated crossroads where light trails braid together (green), a friendly construction site with scaffolding and small drones (orange), a rooftop garden with holographic butterflies (pink), a wall of cracked mirrors with red glitch reflections (red), a quiet warm room with a lamp and two chairs and no neon (warm cream). Each district leaves an empty dark rectangle for cards. Neon reflections on wet asphalt, cables, small people working together, flat even lighting, {suffisso}`

### Un distretto alla volta (qualità migliore, da comporre)

{prompt_distretti}

### Motivi delle famiglie (finestre illustrate)

{prompt_famiglie}

### Dorsi

- `Card back, hexagonal grid of thin cyan #00E5FF neon lines on near-black #07070D, a larger empty hexagon in the centre, symmetrical, 63:88, {suffisso}`
- `Card back, magenta #FF2A6D circuit traces converging on an empty gear shape in the centre, near-black #07070D, symmetrical, 63:88, {suffisso}`
- `Card back, horizontal red #FF3355 glitch noise bands on near-black, a large broken question-mark shape in the centre, 63:88, {suffisso}`

### Copertina della scatola

`Two hands from different people placing two glowing cards side by side on a wet neon-lit table, the cards' light merging into a new shape that floats above them, rainy night city blurred behind, square format, {suffisso}`

## 8. Note di stampa

- I neon escono dalla gamma CMYK: in stampa appaiono più spenti. Per un effetto vivo
  servono inchiostri fluorescenti come quinto colore, altrimenti va accettata la resa.
- Per le grandi campiture scure si usa il nero ricco: C60 M40 Y40 K100.
- Il testo sotto 12 pt si stampa solo in nero (K) o bianco, mai in quadricromia.
- Una prova di stampa in bianco e nero deve permettere di riconoscere famiglie e territori dalle icone.

## 9. Dati delle carte

I testi vanno stampati esattamente così. Il codice compare in piccolo nell'intestazione.

### Materia · {n_mat} carte

{materie}

### Meccanismo · {n_mec} carte

{meccanismi}

### Controcampo · {n_dom} carte

{domande}

## 10. Criteri di accettazione

- [ ] {n_tot} carte: {n_mat} Materia, {n_mec} Meccanismo, {n_dom} Controcampo, con codici e testi identici al paragrafo 9.
- [ ] Il testo delle carte è di almeno 9 pt, su pannello pieno, con contrasto di almeno 4,5:1.
- [ ] Ogni famiglia è riconoscibile anche senza colore (icona e nome nel piede della carta).
- [ ] Le immagini generate non contengono lettere né marchi.
- [ ] Ogni distretto del tabellone ha un'area libera per le coppie di carte, di almeno 140 × 95 mm.
- [ ] Presenza è l'unico distretto senza neon; Controcampo l'unico con il glitch.
- [ ] Dorsi diversi e riconoscibili per i tre mazzi.
- [ ] Regolamento leggibile anche nella versione chiara.
"""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Brief grafico di Impollina — Edizione Neon")
    p.add_argument("--atlante", default=str(sq.DEFAULT_ATLAS))
    p.add_argument("--md", default=str(BRIEF), help="percorso del brief in Markdown")
    p.add_argument("--json", help="scrive anche i dati in JSON")
    args = p.parse_args(argv)
    atlas = sq.load_atlas(Path(args.atlante))
    Path(args.md).write_text(brief(atlas), encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(dati(atlas), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Brief scritto in {args.md}" + (f"; dati in {args.json}" if args.json else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
