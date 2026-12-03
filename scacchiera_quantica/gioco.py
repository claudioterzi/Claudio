#!/usr/bin/env python3
"""Impollina — gioco da tavolo cooperativo della Scacchiera Quantica.

Genera dall'atlante un kit stampabile: tabellone, regole e carte
(Materia, Meccanismo, Controcampo). Le carte sono quelle dell'atlante:
cambiando l'atlante cambia il mazzo.

Uso:
    python3 gioco.py                       # scrive gioco_impollina.html
    python3 gioco.py --out kit.html
    python3 gioco.py --frammento page.html # solo contenuto, per una pagina ospitata
"""
from __future__ import annotations

import argparse
import html
from pathlib import Path

try:
    from . import scacchiera as sq
except ImportError:  # eseguito come script dalla sua cartella
    import scacchiera as sq

OUT = sq.ROOT / "gioco_impollina.html"

CONTROCAMPO = [
    "Chi resta escluso da questa invenzione?",
    "Esiste già una versione semplice, senza tecnologia?",
    "Il secondo campo aggiunge qualcosa o fa solo da decorazione?",
    "Che cosa succede se il meccanismo non funziona?",
    "Quale influenza esercita sulle scelte delle persone? Come la rendi visibile?",
    "Chi la pagherebbe, e chi ci guadagnerebbe?",
    "Che cosa ti farebbe cambiare idea?",
    "Che cosa si rompe se la usano mille persone?",
    "Che cosa ne penserebbe una persona scettica?",
    "Quali dati raccoglie, e servono davvero?",
    "Che cosa resta se togli lo schermo?",
    "Come la spiegheresti a un bambino di dieci anni?",
]

TERRITORI = {
    "GENESI": "Qui stanno i mazzi: ogni invenzione nasce da qui.",
    "CONVERGENZA": "Belle, ancora da pensare. Si possono riaprire con un Incontro.",
    "CANTIERE": "Si possono provare davvero in 7 giorni.",
    "NON NECESSARIO": "Inutili e bellissime. Non vanno giustificate.",
    "CONTROCAMPO": "Domande aperte: nessuno ha saputo rispondere.",
    "PRESENZA": "A fine partita: qui non si vince e non si perde.",
}

# Un momento di una partita a tre giocatori, a metà.
ESEMPIO = {
    "CANTIERE": [("moda", "tessuti", "musica", "che generano composizioni sonore attraverso il movimento"),
                 ("cucina", "ricette", "memoria", "che evocano epoche e ricordi")],
    "CONVERGENZA": [("realtà virtuale", "universi", "filosofia", "che obbediscono alle diverse concezioni filosofiche")],
    "NON NECESSARIO": [("robotica", "macchine lente", "comunità", "che si reggono sul dono e non sullo scambio")],
    "CONTROCAMPO": [("scienza dei dati", "osservatori civici", "memoria", "che conservano anche ciò che è stato scartato")],
}
DOMANDA_ESEMPIO = "Quali dati raccoglie, e servono davvero?"

FAMIGLIE = {
    "arti": "#e0452b", "quotidiano": "#d99a00", "pensiero": "#2550a8",
    "tecnologie": "#0e8a6a", "concetti": "#8a3fb0", "scienze": "#1c95cf",
}


def deck(atlas: sq.Atlas) -> dict[str, list[dict]]:
    materie, meccanismi = [], []
    for campo, spec in atlas.campi.items():
        for m in spec["materie"]:
            materie.append({"campo": campo, "famiglia": spec["famiglia"], "testo": m["nome"], "pallini": m["soglia"]})
        for k in spec["meccanismi"]:
            meccanismi.append({"campo": campo, "famiglia": spec["famiglia"], "testo": k["testo"],
                               "pallini": k["complessita"]})
    return {"materie": materie, "meccanismi": meccanismi, "controcampo": list(CONTROCAMPO)}


def find_card(cards: list[dict], campo: str, testo: str) -> dict:
    for c in cards:
        if c["campo"] == campo and c["testo"] == testo:
            return c
    raise KeyError(f"carta assente: {campo} / {testo}")


def entra_in_cantiere(materia: dict, meccanismo: dict) -> bool:
    """Regola del cantiere: al massimo 4 pallini (equivale a fattibilità stimata ≥ 0.5)."""
    return materia["pallini"] + meccanismo["pallini"] <= 4


def e(text: str) -> str:
    return html.escape(text, quote=True)


def dots(n: int) -> str:
    return f'<span class="dots" aria-label="{n} su 3">' + "●" * n + "○" * (3 - n) + "</span>"


def card(c: dict, tipo: str, mini: bool = False) -> str:
    cls = "card mini" if mini else "card"
    etichetta = "" if mini else f"<span>{tipo}</span>"
    return (f'<div class="{cls}" style="--f:{FAMIGLIE[c["famiglia"]]}" title="{tipo}">'
            f'<div class="cb"><span>{e(c["campo"])}</span>{etichetta}</div>'
            f'<p class="ct">{e(c["testo"])}</p>'
            f'<div class="cf"><span>{e(c["famiglia"])}</span>{dots(c["pallini"])}</div></div>')


def question_card(q: str, mini: bool = False) -> str:
    cls = "card q mini" if mini else "card q"
    return f'<div class="{cls}"><div class="cb"><span>Controcampo</span><span>?</span></div><p class="ct">{e(q)}</p></div>'


def render(atlas: sq.Atlas) -> tuple[str, str]:
    d = deck(atlas)
    fields = []
    for nome, desc in TERRITORI.items():
        inner = ""
        if nome == "GENESI":
            inner = ('<div class="pile"><div class="back m">Materia<b>44</b></div>'
                     '<div class="back k">Meccanismo<b>44</b></div><div class="back q">Controcampo<b>12</b></div></div>')
        for cm, m, ck, k in ESEMPIO.get(nome, []):
            a, b = find_card(d["materie"], cm, m), find_card(d["meccanismi"], ck, k)
            inner += f'<div class="pair">{card(a, "Materia", True)}{card(b, "Meccanismo", True)}</div>'
        if nome == "CONTROCAMPO":
            inner += question_card(DOMANDA_ESEMPIO, True)
        slug = nome.lower().replace(" ", "-")
        fields.append(f'<section class="t t-{slug}"><h3>{e(nome.capitalize())}</h3><p>{e(desc)}</p>'
                      f'<div class="slot">{inner}</div></section>')
    materie = "".join(card(c, "Materia") for c in d["materie"])
    meccanismi = "".join(card(c, "Meccanismo") for c in d["meccanismi"])
    domande = "".join(question_card(q) for q in d["controcampo"])
    legenda = "".join(f'<li><i style="background:{c}"></i>{e(f)}</li>' for f, c in FAMIGLIE.items())
    head = HEAD
    body = BODY.format(board="".join(fields), materie=materie, meccanismi=meccanismi, domande=domande,
                       legenda=legenda, n_m=len(d["materie"]), n_k=len(d["meccanismi"]), n_q=len(d["controcampo"]))
    return head, body


def document(head: str, body: str) -> str:
    return ('<!doctype html>\n<html lang="it">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            f'{head}</head>\n<body>\n{body}</body>\n</html>\n')


HEAD = """<title>Il gioco Impollina</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Rubik:wght@500;700;800&family=Atkinson+Hyperlegible:wght@400;700&display=swap" rel="stylesheet">
<style>
/* VOICE occasion: un gioco da tavolo cooperativo, vivace ma leggibile
   IDEA la scatola aperta: tabellone, foglio delle regole, fogli di carte da ritagliare
   PICTURE il tabellone a sei territori con una partita a metà, carte vere sopra
   COLOUR fondo bianco, tabellone blu notte, sei colori di famiglia sulle carte, territori pieni
   TYPE Rubik 800 per titoli e territori + Atkinson Hyperlegible per regole e carte
   LAYOUT titolo in alto, tabellone a tutta larghezza; regole in due colonne; carte in griglia. Telefono: tutto in colonna, tabellone 2×3 */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0d1226);--ink:light-dark(#141a33,#eef1fb);--soft:light-dark(#5a6180,#a9b0cc);--line:light-dark(#d9dcea,#2b3352);--board:#172554;--panel:light-dark(#f3f5fb,#151c38)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Atkinson Hyperlegible",system-ui,sans-serif;overflow-x:clip}
.band{padding-block:clamp(24px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1240px;margin:0 auto}
h1,h2,h3{font-family:Rubik,system-ui,sans-serif;line-height:1.05;letter-spacing:-.02em;margin:0}
h1{font-size:clamp(34px,5vw,52px);font-weight:800}
h2{font-size:clamp(24px,3vw,32px);font-weight:700;margin-bottom:14px}
.top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:12px 32px;margin-bottom:20px}
.top p{margin:6px 0 0;color:var(--soft);max-width:60ch}
.facts{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}
.facts li{border:2px solid var(--ink);border-radius:999px;padding:4px 12px;font-weight:700;white-space:nowrap}
.board{background:var(--board);border-radius:18px;padding:clamp(10px,1.6vw,18px);display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(8px,1.2vw,14px)}
.t{border-radius:12px;padding:12px;min-height:220px;display:flex;flex-direction:column;gap:6px;color:#141a33}
.t h3{font-size:clamp(18px,2vw,22px);font-weight:800}
.t p{margin:0;font-size:14px;line-height:1.35}
.slot{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-start;margin-top:auto;padding-top:6px}
.t-genesi{background:#ffd23f}.t-convergenza{background:#3bb273}.t-cantiere{background:#f28c28}
.t-non-necessario{background:#f7a1c4}.t-controcampo{background:#2d3047;color:#fff}.t-presenza{background:#eef2f6;outline:2px dashed #8a93b3;outline-offset:-8px}
.caption{margin:10px 0 0;color:var(--soft);font-size:14px}
.pair{display:flex;gap:4px}
.pile{display:flex;gap:8px}
.back{width:88px;aspect-ratio:63/88;border-radius:8px;color:#fff;font:700 11px/1.2 Rubik,sans-serif;display:flex;flex-direction:column;justify-content:space-between;padding:8px;box-shadow:3px 3px 0 rgba(0,0,0,.25),6px 6px 0 rgba(0,0,0,.15)}
.back b{font-size:22px}.back.m{background:#172554}.back.k{background:#0e8a6a}.back.q{background:#2d3047;border:2px solid #fff}
.card{--f:#2d3047;background:#fff;color:#141a33;border:1px solid #c9cddd;border-radius:10px;overflow:hidden;display:flex;flex-direction:column;aspect-ratio:63/88}
.cb{background:var(--f);color:#fff;display:flex;justify-content:space-between;gap:6px;padding:6px 9px;font:700 13px/1.2 Rubik,sans-serif}
.cb span:last-child:not(:first-child){flex:none}
.ct{margin:0;padding:10px;font-weight:700;font-size:16px;line-height:1.3;flex:1}
.ct::first-letter{text-transform:uppercase}
.cf{display:flex;justify-content:space-between;align-items:center;padding:6px 9px;border-top:1px solid #e3e6f0;font-size:13px;color:#5a6180}
.dots{color:var(--f);letter-spacing:2px;font-size:14px}
.q .cb{background:#2d3047}.q .ct{font-weight:400}
.mini{width:92px}.mini .cb{font-size:9px;padding:3px 5px}.mini .ct{font-size:10px;padding:5px;line-height:1.25}.mini .cf{font-size:9px;padding:3px 5px}.mini .dots{font-size:10px;letter-spacing:1px}
.rules{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:clamp(20px,4vw,56px)}
.rules ol{margin:0;padding-left:1.3em}.rules li{margin-bottom:10px}
.rules h3{font-size:20px;margin:18px 0 6px}.rules h3:first-child{margin-top:0}
.rules p{margin:0 0 10px}
.box{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.win{list-style:none;padding:0;margin:0}.win li{padding-left:28px;position:relative;margin-bottom:8px}
.win li::before{content:"✓";position:absolute;left:0;font-weight:700;color:#3bb273}
code{font-size:14px;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:1px 5px;overflow-wrap:anywhere}
.legend{display:flex;flex-wrap:wrap;gap:8px 16px;list-style:none;padding:0;margin:0 0 16px}
.legend i{display:inline-block;width:14px;height:14px;border-radius:4px;margin-right:6px;vertical-align:-2px}
.sheet{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
details{border-top:2px solid var(--ink);padding-top:12px;margin-top:20px}
summary{cursor:pointer;font:700 20px/1.2 Rubik,sans-serif;margin-bottom:14px}
.note{color:var(--soft);font-size:14px}
@media(max-width:860px){.board{grid-template-columns:repeat(2,minmax(0,1fr))}.rules{grid-template-columns:minmax(0,1fr)}}
@media(max-width:440px){.board{grid-template-columns:minmax(0,1fr)}.t{min-height:0}}
@media print{body{background:#fff;color:#000}.band{padding:0}.board{break-after:page}.sheet{grid-template-columns:repeat(3,63mm);gap:0}.sheet .card{width:63mm;height:88mm;border-radius:0;border:1px dashed #999;break-inside:avoid}details{break-before:page}summary{list-style:none}}
</style>
"""

BODY = """<header class="band"><div class="wrap">
<div class="top"><div><h1>Impollina</h1>
<p>Il gioco da tavolo della Scacchiera Quantica. Una materia di un campo incontra il meccanismo di un altro, e nasce un'invenzione che nessuno aveva previsto.</p></div>
<ul class="facts"><li>3–6 giocatori</li><li>30–45 minuti</li><li>dai 10 anni</li><li>cooperativo</li></ul></div>
<div class="board">{board}</div>
<p class="caption">Esempio di partita a tre giocatori, a metà: due invenzioni nel cantiere (ne serve una per giocatore), una nel non necessario, tutte e sei le famiglie già sul tabellone.</p>
</div></header>

<main>
<section class="band"><div class="wrap rules">
<div>
<h2>Come si gioca</h2>
<h3>Preparazione</h3>
<p>Mescolate tre mazzi separati (Materia, Meccanismo, Controcampo) e metteteli su Genesi. Ognuno pesca 3 Materie e 3 Meccanismi. Inizia chi ha inventato qualcosa più di recente.</p>
<h3>Il turno</h3>
<ol>
<li><b>Componi.</b> Gioca una Materia e un Meccanismo di campi diversi e leggi l'invenzione ad alta voce: «Tessuti» + «che generano composizioni sonore attraverso il movimento».</li>
<li><b>Racconta.</b> In 30 secondi: che cos'è, per chi è, dove la useresti.</li>
<li><b>Controcampo.</b> Chi siede alla tua sinistra pesca una carta Controcampo e te la legge. Hai un minuto per rispondere.</li>
<li><b>Il tavolo sceglie.</b> Al tre gli altri indicano insieme un territorio: Cantiere, Convergenza o Non necessario. Decide la maggioranza; in parità decidi tu. Prima del voto, chi ha letto la domanda dice se ha avuto una risposta: se no, l'invenzione va in Controcampo e non si vota.</li>
<li><b>Pesca</b> fino a tornare a 3 Materie e 3 Meccanismi.</li>
</ol>
<h3>Incontro</h3>
<p>Invece di comporre, puoi riaprire un'invenzione in Convergenza: prendine una carta e uniscila a una carta della tua mano di tipo opposto e di campo diverso. La carta rimasta sola torna in fondo al suo mazzo. Poi prosegui da «Racconta».</p>
</div>
<div>
<div class="box">
<h3>Regola del cantiere</h3>
<p>Un'invenzione votata per il Cantiere ci entra solo se i pallini delle due carte sommano al massimo 4. Con più pallini il tavolo deve descriverne, in una frase, una versione semplice e senza tecnologia; se non ci riesce, l'invenzione va in Convergenza.</p>
<h3>Si vince insieme se, alla fine</h3>
<ul class="win">
<li>nel Cantiere ci sono tante invenzioni quanti giocatori;</li>
<li>nel Non necessario ce n'è almeno una;</li>
<li>sul tabellone compaiono tutte e sei le famiglie di colore.</li>
</ul>
<p>Altrimenti la Scacchiera ha confermato sé stessa: rimescolate e rigiocate.</p>
<h3>Fine della partita</h3>
<p>Dopo 4 giri completi, o prima se finisce il mazzo Materia o Meccanismo. Il mazzo Controcampo non chiude la partita: quando finisce, rimescolate le domande già lette. Prima si controlla la vittoria. Poi ognuno sceglie un'invenzione da qualunque territorio, la posa in Presenza e dice perché ci tornerebbe. Non vale niente, ed è il momento più importante.</p>
</div>
<h3>Dopo la partita</h3>
<p>Le invenzioni del Cantiere possono diventare un esperimento vero: sceglietene una, registratela con <code>python3 scacchiera.py seme "..."</code> e provatela in 7 giorni con 3 persone. L'esito si registra con <code>valuta</code>.</p>
</div>
</div></section>

<section class="band"><div class="wrap">
<h2>Le carte</h2>
<p class="note">Ritagliate i fogli nel formato 63 × 88 mm. I pallini indicano quanto è difficile realizzare la materia o il meccanismo. Il colore indica la famiglia del campo.</p>
<ul class="legend">{legenda}</ul>
<details open><summary>Materia · {n_m} carte</summary><div class="sheet">{materie}</div></details>
<details open><summary>Meccanismo · {n_k} carte</summary><div class="sheet">{meccanismi}</div></details>
<details open><summary>Controcampo · {n_q} carte</summary><div class="sheet">{domande}</div></details>
<p class="note">Il mazzo è generato dall'atlante della Scacchiera Quantica (<code>scacchiera_quantica/atlante.json</code>): aggiungendo un campo all'atlante, il gioco riceve nuove carte.</p>
</div></section>
</main>
"""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Genera il kit stampabile del gioco Impollina")
    p.add_argument("--atlante", default=str(sq.DEFAULT_ATLAS))
    p.add_argument("--out", default=str(OUT))
    p.add_argument("--frammento", help="scrive anche il solo contenuto, senza <html> e <body>")
    args = p.parse_args(argv)
    head, body = render(sq.load_atlas(Path(args.atlante)))
    Path(args.out).write_text(document(head, body), encoding="utf-8")
    if args.frammento:
        Path(args.frammento).write_text(head + body, encoding="utf-8")
    d = deck(sq.load_atlas(Path(args.atlante)))
    print(f"Kit scritto in {args.out}: {len(d['materie'])} Materie, {len(d['meccanismi'])} Meccanismi, "
          f"{len(d['controcampo'])} Controcampo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
