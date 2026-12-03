#!/usr/bin/env python3
"""Le Porte della Creazione: dall'invenzione di Impollina a qualcosa di reale.

Un'invenzione del gioco (una carta Materia + una carta Meccanismo) attraversa
una porta e diventa una cosa vera: una canzone con Suno, un piatto cucinato
aprendo il frigo, un'immagine, un racconto, un prototipo, un oggetto fatto a
mano, un incontro con delle persone.

La Scacchiera non si collega a internet e non usa servizi esterni: prepara il
kit (passi, testi da incollare, regole di sicurezza) e la persona lo usa.

Uso:
    python3 porte.py MAT-18 MEC-01                   # porte naturali dei due campi
    python3 porte.py MAT-18 MEC-01 --porta cucina
    python3 porte.py MAT-04 MEC-01 --porta canzone --genere "synthwave"
    python3 porte.py --elenco                        # tutte le porte
"""
from __future__ import annotations

import argparse

try:
    from . import brief_grafico as bg
    from . import scacchiera as sq
except ImportError:  # eseguito come script dalla sua cartella
    import brief_grafico as bg
    import scacchiera as sq

PORTE = {
    "canzone": ("Canzone", "Suno (o uno strumento vero)", "30 minuti"),
    "cucina": ("Cucina", "il tuo frigo e i tuoi fornelli", "45 minuti"),
    "immagine": ("Immagine", "matite e carta, oppure un generatore di immagini", "30 minuti"),
    "racconto": ("Racconto", "carta e penna, oppure Claude", "30 minuti"),
    "prototipo": ("Prototipo", "Claude, per una piccola app o pagina interattiva", "45 minuti"),
    "oggetto": ("Oggetto", "materiali di casa: cartone, stoffa, colla, semi, filo", "60 minuti"),
    "incontro": ("Incontro", "2–4 persone vere e un posto", "20 minuti"),
}

PORTA_DEL_CAMPO = {
    "musica": "canzone", "teatro": "incontro", "pittura": "immagine", "arte": "immagine",
    "moda": "oggetto", "architettura": "oggetto", "cucina": "cucina", "gioco": "oggetto",
    "comunità": "incontro", "filosofia": "racconto", "letteratura": "racconto", "educazione": "incontro",
    "storia": "racconto", "realtà virtuale": "prototipo", "intelligenza artificiale": "prototipo",
    "simulazione": "prototipo", "robotica": "oggetto", "memoria": "racconto", "possibilità": "racconto",
    "astronomia": "incontro", "ecologia": "oggetto", "scienza dei dati": "prototipo",
}

# timbri per lo stile di Suno: inglese, perché il campo «Style» li riconosce meglio
TIMBRI = {
    "musica": "layered vocal harmonies, rhythmic hooks", "moda": "runway electro pulse, crisp hi-hats",
    "filosofia": "contemplative spoken-word passages", "realtà virtuale": "wide spatial synth pads, immersive reverb",
    "teatro": "theatrical build, call-and-response choir", "intelligenza artificiale": "vocoder textures, generative arpeggios",
    "pittura": "lush slow-blooming layers", "architettura": "big room reverb, steady groove",
    "cucina": "kitchen percussion, sizzling textures, warm acoustic guitar", "memoria": "nostalgic lo-fi, tape warmth",
    "letteratura": "storytelling verses, intimate vocal", "simulazione": "evolving modular synth, polyrhythms",
    "educazione": "uplifting singalong chorus", "gioco": "playful chiptune accents, bouncy rhythm",
    "arte": "experimental collage, open arrangement", "possibilità": "dreamy shifting chords",
    "storia": "folk ballad roots, timeless melody", "astronomia": "cosmic ambient swells",
    "ecologia": "organic textures, rain field recordings", "comunità": "group claps, communal chorus",
    "scienza dei dati": "precise minimal techno pulse", "robotica": "mechanical percussion, glitchy synths",
}

ONESTA = [
    "Dichiara che cosa hai fatto tu e che cosa ha fatto uno strumento di IA.",
    "Non usare nomi, voci o volti di persone reali senza il loro consenso.",
    "Non mettere dati personali nei servizi esterni.",
]


def trova(atlas: sq.Atlas, codice: str) -> dict:
    for lista in bg.carte(atlas).values():
        for c in lista:
            if c["codice"] == codice.upper():
                return c
    raise SystemExit(f"Carta sconosciuta: {codice}. Usa i codici del gioco, per esempio MAT-18 e MEC-01.")


def invenzione(atlas: sq.Atlas, cod_materia: str, cod_meccanismo: str) -> dict:
    m, k = trova(atlas, cod_materia), trova(atlas, cod_meccanismo)
    if not m["codice"].startswith("MAT") or not k["codice"].startswith("MEC"):
        raise SystemExit("Servono una carta Materia (MAT-..) e una carta Meccanismo (MEC-..).")
    if m["campo"] == k["campo"]:
        raise SystemExit("Le due carte devono venire da campi diversi.")
    frase = f"{m['testo'][:1].upper()}{m['testo'][1:]} {k['testo']}"
    return {"materia": m, "meccanismo": k, "frase": frase,
            "porte_naturali": list(dict.fromkeys([PORTA_DEL_CAMPO[m["campo"]], PORTA_DEL_CAMPO[k["campo"]]]))}


def stile_suno(inv: dict, genere: str) -> str:
    parti = [genere, TIMBRI[inv["materia"]["campo"]], TIMBRI[inv["meccanismo"]["campo"]],
             "italian vocals", "hopeful, nocturnal"]
    return ", ".join(parti)[:1000]


def kit(inv: dict, porta: str, genere: str = "synthwave pop") -> str:
    nome, strumento, tempo = PORTE[porta]
    f = inv["frase"]
    righe = [f"## Porta {nome}: «{f}»", "", f"**Strumento:** {strumento}. **Tempo:** {tempo}.", ""]
    if porta == "canzone":
        righe += [
            "1. Apri Suno e scegli la modalità personalizzata (*Custom*).",
            "2. Nel campo **Style** incolla:", "", f"   `{stile_suno(inv, genere)}`", "",
            "3. Nel campo **Lyrics** incolla un testo con le sezioni tra parentesi quadre: "
            "[Verse 1], [Chorus], [Verse 2], [Bridge]. Le parole tra parentesi non vengono cantate.",
            "4. Se non hai un testo, chiedilo a Claude con questo messaggio:", "",
            f"   > Scrivi il testo di una canzone in italiano su questa invenzione: «{f}». "
            "Struttura: [Verse 1], [Pre-Chorus], [Chorus], [Verse 2], [Chorus], [Bridge], [Final Chorus]. "
            "Ritornello breve e facile da cantare. Massimo 1800 caratteri. Niente nomi di artisti.", "",
            "5. Genera due versioni, ascoltatele insieme e scegliete la migliore.",
            "",
            "**Da sapere:**",
            "- il campo Style accetta circa 1000 caratteri e il testo circa 5000; le parole più importanti vanno all'inizio;",
            "- con il piano gratuito il download può non essere disponibile;",
            "- l'uso commerciale dipende dal piano e dai termini di Suno, da verificare prima di pubblicare.",
        ]
    elif porta == "cucina":
        righe += [
            "1. **Apri il frigo** e scrivi 5 ingredienti che hai davvero. Controlla le scadenze.",
            f"2. Leggete l'invenzione ad alta voce: «{f}». Decidete come il piatto la rende vera: "
            "un ingrediente, una forma, un gesto, un modo di servirlo.",
            "3. Cucinate in 45 minuti, con quello che c'è. Niente spesa: il limite fa parte del gioco.",
            "4. Assaggiate insieme e date un nome al piatto.",
            "5. Fotografate il piatto e scrivete la ricetta in cinque righe.",
            "",
            "Se vi serve un'idea, chiedete a Claude:", "",
            f"   > Ho in frigo: [elenco]. Proponi tre ricette semplici, pronte in 45 minuti, che interpretino "
            f"l'invenzione «{f}». Per ognuna: ingredienti, passi, e in che cosa il piatto la rende vera.", "",
            "**Sicurezza:** chiedete prima allergie e intolleranze di chi assaggia. "
            "Chi ha meno di 14 anni usa coltelli e fornelli con un adulto. Lavatevi le mani. "
            "Niente cibi scaduti, e attenzione a carne, pesce e uova crudi.",
        ]
    elif porta == "immagine":
        righe += [
            "1. Disegnala a mano in 20 minuti: è la via più vera.",
            "2. Oppure usa un generatore di immagini con questo testo (in inglese, perché lo capisce meglio):", "",
            f"   `An illustration of {inv['materia']['testo']} ({inv['materia']['campo']}) that work like this: "
            f"\"{inv['meccanismo']['testo']}\" ({inv['meccanismo']['campo']}). Show one person using it, "
            "night city light, no text, no logos.`", "",
            "3. Appendila o mettila come sfondo per una settimana. Che cosa ti fa venire in mente?",
        ]
    elif porta == "racconto":
        righe += [
            f"1. Scrivi una pagina: il giorno in cui qualcuno usa per la prima volta «{f}».",
            "2. Regola: il racconto deve contenere un problema che l'invenzione non risolve.",
            "3. Leggilo ad alta voce a una persona.",
            "", "Con Claude:", "",
            f"   > Scriviamo insieme un racconto di una pagina in cui qualcuno usa per la prima volta «{f}». "
            "Fammi tre domande sul personaggio prima di scrivere.",
        ]
    elif porta == "prototipo":
        righe += [
            "1. Apri Claude e incolla:", "",
            f"   > Costruisci una piccola pagina web interattiva che faccia provare in un minuto «{f}». "
            "Senza account, senza raccolta di dati, funzionante sul telefono.", "",
            "2. Provala con due persone e annota che cosa non capiscono.",
            "3. Chiedi una sola modifica, quella più importante.",
        ]
    elif porta == "oggetto":
        righe += [
            f"1. Disegna «{f}» su un foglio: tre viste, a mano.",
            "2. Costruisci un modello con quello che hai in casa: cartone, stoffa, filo, colla, semi.",
            "3. Deve fare davvero una cosa, anche piccola. Il resto può essere finto.",
            "4. Fotografalo mentre qualcuno lo usa.",
            "",
            "**Sicurezza:** forbici, taglierini e colla a caldo con attenzione. Se usi una macchina "
            "(stampante 3D, fresa), controlla tu ogni file e conferma a mano prima di ogni lavorazione.",
        ]
    elif porta == "incontro":
        righe += [
            f"1. Invita da 2 a 4 persone e spiega in un minuto «{f}».",
            "2. Provatela insieme per 20 minuti, anche in una versione semplice e senza tecnologia.",
            "3. Alla fine ognuno dice una cosa che terrebbe e una che cambierebbe.",
            "",
            "**Rispetto:** chi partecipa può andarsene quando vuole. Niente foto o registrazioni senza il permesso di tutti.",
        ]
    righe += ["", "**Regole oneste:**"] + [f"- {r}" for r in ONESTA]
    righe += ["", "**Ritorno nella Scacchiera:** registra ciò che hai creato come nuovo seme, così anche questa creazione "
              "può impollinare altre idee:", "",
              f"   `python3 scacchiera.py seme \"{nome}: {f}\"`"]
    return "\n".join(righe)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Le Porte della Creazione di Impollina")
    p.add_argument("materia", nargs="?", help="codice di una carta Materia, per esempio MAT-18")
    p.add_argument("meccanismo", nargs="?", help="codice di una carta Meccanismo, per esempio MEC-01")
    p.add_argument("--porta", choices=sorted(PORTE), help="la porta da attraversare")
    p.add_argument("--genere", default="synthwave pop", help="genere musicale per la porta canzone")
    p.add_argument("--atlante", default=str(sq.DEFAULT_ATLAS))
    p.add_argument("--elenco", action="store_true", help="mostra tutte le porte")
    args = p.parse_args(argv)
    if args.elenco or not (args.materia and args.meccanismo):
        for chiave, (nome, strumento, tempo) in PORTE.items():
            campi = ", ".join(c for c, v in PORTA_DEL_CAMPO.items() if v == chiave)
            print(f"{nome}: {strumento}, {tempo}. Porta naturale di: {campi}.")
        return 0
    from pathlib import Path
    inv = invenzione(sq.load_atlas(Path(args.atlante)), args.materia, args.meccanismo)
    porte = [args.porta] if args.porta else inv["porte_naturali"]
    print(f"# Invenzione: «{inv['frase']}»\n")
    print("\n\n".join(kit(inv, p, args.genere) for p in porte))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
