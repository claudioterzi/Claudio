#!/usr/bin/env python3
"""Collaudo di Impollina: migliaia di partite simulate per trovare i punti deboli delle regole.

È una SIMULAZIONE: i giocatori sono modelli semplici, non persone. Serve a
scoprire difetti meccanici (mazzi che finiscono, condizioni impossibili o
troppo facili, regole in conflitto), non a misurare il divertimento.

Due modelli di tavolo:
- "casuale": coppie e voti a caso, nessuna strategia;
- "cooperativo": il tavolo sceglie coppie e territori per vincere.

Il collaudo del 3 dicembre 2026 ha trovato due difetti nella prima stampa delle regole,
ora corretti in gioco.py e nel brief: il mazzo Controcampo (12 carte) chiudeva la partita
dopo 12 turni, e Presenza toglieva invenzioni prima della verifica della vittoria.

Uso:
    python3 collaudo.py                 # tabella dei risultati
    python3 collaudo.py --partite 5000
"""
from __future__ import annotations

import argparse
import random
from collections import Counter
from dataclasses import dataclass
from itertools import product

try:
    from . import gioco
    from . import scacchiera as sq
except ImportError:  # eseguito come script dalla sua cartella
    import gioco
    import scacchiera as sq

TERRITORI = ("CANTIERE", "CONVERGENZA", "NON NECESSARIO", "CONTROCAMPO")


@dataclass(frozen=True)
class Config:
    giocatori: int = 4
    giri: int = 4
    tavolo: str = "cooperativo"
    p_risposta: float = 0.8            # la domanda del Controcampo riceve risposta
    p_versione_semplice: float = 0.6   # il tavolo trova la versione semplice oltre i 4 pallini
    controcampo_finito: str = "rimescola"  # "fine": la partita finisce (prima stampa delle regole)
    presenza_prima: bool = False           # True: Presenza prima della verifica della vittoria (prima stampa)
    luci: int | None = None                # proposta «Luci della città»: luci accese all'inizio (su 5); None: senza
    luci_regola: str = "tabellone"     # una luce si riaccende con una famiglia nuova sul "tabellone" o nel "quartiere"


@dataclass
class Esito:
    vinta: bool
    turni: int
    fine_anticipata: bool
    blackout: bool
    cantiere: int
    non_necessario: int
    famiglie: int


def coppie_valide(mano_m, mano_k):
    return [(a, b) for a in mano_m for b in mano_k if a["campo"] != b["campo"]]


def famiglie_sul_tabellone(tab) -> set:
    return {c["famiglia"] for lista in tab.values() for inv in lista for c in inv}


def effetto_luci(cfg: Config, coppia, tab, dove: str) -> int:
    """-1 se l'invenzione spegne una luce, +1 se ne riaccende una, 0 altrimenti."""
    fam = {coppia[0]["famiglia"], coppia[1]["famiglia"]}
    qui = {c["famiglia"] for inv in tab[dove] for c in inv}
    if fam <= qui:
        return -1
    riferimento = famiglie_sul_tabellone(tab) if cfg.luci_regola == "tabellone" else qui
    return 1 if fam - riferimento else 0


def scegli_coppia(cfg: Config, valide, tab, rng):
    if cfg.tavolo == "casuale":
        return rng.choice(valide)
    presenti = famiglie_sul_tabellone(tab)

    def punti(coppia):
        a, b = coppia
        nuove = len({a["famiglia"], b["famiglia"]} - presenti)
        facile = a["pallini"] + b["pallini"] <= 4
        bisogno = len(tab["CANTIERE"]) < cfg.giocatori
        return 2 * nuove + (1 if facile and bisogno else 0) + rng.random() * 0.5

    return max(valide, key=punti)


def voto(cfg: Config, coppia, tab, rng) -> str:
    if cfg.tavolo == "casuale":
        return rng.choices(("CANTIERE", "CONVERGENZA", "NON NECESSARIO"), weights=(45, 35, 20))[0]
    preferenze = []
    if not tab["NON NECESSARIO"] and len(tab["CANTIERE"]) >= cfg.giocatori // 2 and rng.random() < 0.5:
        preferenze.append("NON NECESSARIO")
    if len(tab["CANTIERE"]) < cfg.giocatori and rng.random() < 0.8:
        preferenze.append("CANTIERE")
    if not tab["NON NECESSARIO"]:
        preferenze.append("NON NECESSARIO")
    preferenze += [t for t in rng.sample(["CANTIERE", "CONVERGENZA", "NON NECESSARIO"], 3) if t not in preferenze]
    if cfg.luci is not None:  # il tavolo cooperativo evita di spegnere le luci, se può
        for t in preferenze:
            if effetto_luci(cfg, coppia, tab, t) >= 0:
                return t
    return preferenze[0]


def gioca(cfg: Config, mazzo: dict, rng: random.Random) -> Esito:
    mat, mec = mazzo["materie"][:], mazzo["meccanismi"][:]
    dom = list(range(len(mazzo["controcampo"])))
    for m in (mat, mec, dom):
        rng.shuffle(m)
    scarti_dom: list[int] = []
    mani = [([mat.pop() for _ in range(3)], [mec.pop() for _ in range(3)]) for _ in range(cfg.giocatori)]
    tab = {t: [] for t in TERRITORI}
    luci = cfg.luci
    turni, fine_anticipata, blackout = 0, False, False
    for _giro in range(cfg.giri):
        for g in range(cfg.giocatori):
            mano_m, mano_k = mani[g]
            if not dom:
                if cfg.controcampo_finito == "fine":
                    fine_anticipata = True
                    break
                dom, scarti_dom = scarti_dom, []
                rng.shuffle(dom)
            a, b = scegli_coppia(cfg, coppie_valide(mano_m, mano_k), tab, rng)
            mano_m.remove(a)
            mano_k.remove(b)
            scarti_dom.append(dom.pop())
            dove = voto(cfg, (a, b), tab, rng) if rng.random() < cfg.p_risposta else "CONTROCAMPO"
            if dove == "CANTIERE" and a["pallini"] + b["pallini"] > 4 and rng.random() >= cfg.p_versione_semplice:
                dove = "CONVERGENZA"
            if luci is not None:
                luci = min(5, luci + effetto_luci(cfg, (a, b), tab, dove))
            tab[dove].append((a, b))
            turni += 1
            if luci is not None and luci <= 0:
                blackout = True
                break
            if not mat or not mec:
                fine_anticipata = True
                break
            mano_m.append(mat.pop())
            mano_k.append(mec.pop())
        if fine_anticipata or blackout:
            break
    famiglie = len(famiglie_sul_tabellone(tab))  # Presenza è sul tabellone: le famiglie non cambiano
    if cfg.presenza_prima:
        # ognuno porta in Presenza un'invenzione; il tavolo cooperativo la prende da dove non serve
        ordine = ("CONTROCAMPO", "CONVERGENZA", "CANTIERE", "NON NECESSARIO")
        minimi = {"CONTROCAMPO": 0, "CONVERGENZA": 0, "CANTIERE": cfg.giocatori, "NON NECESSARIO": 1}
        for _ in range(cfg.giocatori):
            da = next((t for t in ordine if len(tab[t]) > minimi[t]), None) or next((t for t in ordine if tab[t]), None)
            if da:
                tab[da].pop()
    vinta = (not blackout and len(tab["CANTIERE"]) >= cfg.giocatori and len(tab["NON NECESSARIO"]) >= 1
             and famiglie == 6)
    return Esito(vinta, turni, fine_anticipata, blackout, len(tab["CANTIERE"]), len(tab["NON NECESSARIO"]), famiglie)


def collauda(cfg: Config, mazzo: dict, partite: int = 2000, seed: int = 7) -> dict:
    rng = random.Random(seed)
    esiti = [gioca(cfg, mazzo, rng) for _ in range(partite)]
    n = len(esiti)
    return {
        "vittorie": sum(e.vinta for e in esiti) / n,
        "turni_medi": sum(e.turni for e in esiti) / n,
        "fine_anticipata": sum(e.fine_anticipata for e in esiti) / n,
        "blackout": sum(e.blackout for e in esiti) / n,
        "cantiere_medio": sum(e.cantiere for e in esiti) / n,
        "sei_famiglie": sum(e.famiglie == 6 for e in esiti) / n,
    }


def statistiche_mazzo(mazzo: dict) -> dict:
    coppie = [(a, b) for a in mazzo["materie"] for b in mazzo["meccanismi"] if a["campo"] != b["campo"]]
    facili = sum(a["pallini"] + b["pallini"] <= 4 for a, b in coppie)
    stessa = sum(a["famiglia"] == b["famiglia"] for a, b in coppie)
    pallini = Counter(a["pallini"] + b["pallini"] for a, b in coppie)
    return {"coppie": len(coppie), "cantiere_diretto": facili / len(coppie),
            "stessa_famiglia": stessa / len(coppie), "pallini": dict(sorted(pallini.items()))}


# Il livello iniziale delle luci non conta: le prime invenzioni portano famiglie nuove e riaccendono
# la città entro due turni (verificato in tests/test_collaudo_impollina.py). Basta provarne uno.
VARIANTI = [
    ("prima stampa", {"controcampo_finito": "fine", "presenza_prima": True}),
    ("regole attuali", {}),
    ("attuali + luci (tabellone)", {"luci": 3, "luci_regola": "tabellone"}),
    ("attuali + luci (quartiere)", {"luci": 3, "luci_regola": "quartiere"}),
]


# --- Proposta «La notte di Neo-Agorà» (IPOTESI nata dal collaudo, da provare al tavolo) -------------
# Il mazzo Controcampo è l'orologio: la notte dura 12 domande per qualunque numero di giocatori.
# Una domanda senza risposta manda l'invenzione nello Specchio e brucia una domanda in più.
# Il Cantiere ha sei banchi, uno per colore: una sola invenzione per famiglia della Materia.
# Si vince insieme riempiendo un numero di banchi (facile 4, normale 5, difficile 6) e con almeno
# un'invenzione nel Non necessario, prima che finiscano le domande.

@dataclass(frozen=True)
class ConfigNotte:
    giocatori: int = 4
    tavolo: str = "cooperativo"
    p_risposta: float = 0.8
    p_versione_semplice: float = 0.6
    banchi: int = 5
    domande: int = 12


def gioca_notte(cfg: ConfigNotte, mazzo: dict, rng: random.Random) -> dict:
    mat, mec = mazzo["materie"][:], mazzo["meccanismi"][:]
    rng.shuffle(mat)
    rng.shuffle(mec)
    mani = [([mat.pop() for _ in range(3)], [mec.pop() for _ in range(3)]) for _ in range(cfg.giocatori)]
    banchi: dict[str, tuple] = {}
    non_necessario = 0
    domande, turni, g = cfg.domande, 0, 0
    while domande > 0:
        mano_m, mano_k = mani[g % cfg.giocatori]
        valide = coppie_valide(mano_m, mano_k)
        if cfg.tavolo == "casuale":
            a, b = rng.choice(valide)
        else:
            def punti(c):
                libero = c[0]["famiglia"] not in banchi
                return 3 * libero + (1 if c[0]["pallini"] + c[1]["pallini"] <= 4 else 0) + rng.random() * 0.5
            a, b = max(valide, key=punti)
        mano_m.remove(a)
        mano_k.remove(b)
        domande -= 1
        turni += 1
        if rng.random() >= cfg.p_risposta:
            domande -= 1  # lo Specchio brucia una domanda in più
        else:
            libero = a["famiglia"] not in banchi
            if cfg.tavolo == "casuale":
                dove = rng.choices(("CANTIERE", "CONVERGENZA", "NON NECESSARIO"), weights=(45, 35, 20))[0]
            elif non_necessario == 0 and (not libero or len(banchi) >= cfg.banchi - 1):
                dove = "NON NECESSARIO"
            else:
                dove = "CANTIERE" if libero else "CONVERGENZA"
            if dove == "CANTIERE" and libero:
                if a["pallini"] + b["pallini"] <= 4 or rng.random() < cfg.p_versione_semplice:
                    banchi[a["famiglia"]] = (a, b)
            elif dove == "NON NECESSARIO":
                non_necessario += 1
        if len(banchi) >= cfg.banchi and non_necessario >= 1:
            return {"vinta": True, "turni": turni}
        mano_m.append(mat.pop())
        mano_k.append(mec.pop())
        g += 1
    return {"vinta": False, "turni": turni}


def collauda_notte(cfg: ConfigNotte, mazzo: dict, partite: int = 2000, seed: int = 11) -> dict:
    rng = random.Random(seed)
    esiti = [gioca_notte(cfg, mazzo, rng) for _ in range(partite)]
    return {"vittorie": sum(e["vinta"] for e in esiti) / partite,
            "turni_medi": sum(e["turni"] for e in esiti) / partite}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Collaudo simulato di Impollina")
    p.add_argument("--partite", type=int, default=2000)
    args = p.parse_args(argv)
    mazzo = gioco.deck(sq.load_atlas())
    s = statistiche_mazzo(mazzo)
    print(f"Coppie giocabili: {s['coppie']}. Entrano subito nel Cantiere (≤ 4 pallini): {s['cantiere_diretto']:.0%}. "
          f"Stessa famiglia: {s['stessa_famiglia']:.0%}. Somma dei pallini: {s['pallini']}\n")
    print("giocatori | tavolo | regole | vittorie | turni | fine anticipata | blackout | 6 famiglie")
    for n, tavolo in product((3, 4, 6), ("casuale", "cooperativo")):
        for nome, kw in VARIANTI:
            r = collauda(Config(giocatori=n, tavolo=tavolo, **kw), mazzo, args.partite)
            print(f"{n} | {tavolo} | {nome} | {r['vittorie']:.0%} | {r['turni_medi']:.1f} | "
                  f"{r['fine_anticipata']:.0%} | {r['blackout']:.0%} | {r['sei_famiglie']:.0%}")
    print("\nProposta «La notte di Neo-Agorà»: 12 domande, sei banchi nel Cantiere, risposte all'80%")
    print("giocatori | tavolo | banchi da riempire | vittorie | turni")
    for n, tavolo, banchi in product((3, 4, 6), ("casuale", "cooperativo"), (4, 5, 6)):
        r = collauda_notte(ConfigNotte(giocatori=n, tavolo=tavolo, banchi=banchi), mazzo, args.partite)
        print(f"{n} | {tavolo} | {banchi} | {r['vittorie']:.0%} | {r['turni_medi']:.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
