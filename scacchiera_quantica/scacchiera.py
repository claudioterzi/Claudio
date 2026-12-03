#!/usr/bin/env python3
"""Scacchiera Quantica v2 — laboratorio creativo locale, trasparente e interrompibile.

Cinque motori, ognuno avviato soltanto da un comando esplicito:

1. memoria    — archivio JSON versionato di semi, idee, collegamenti ed eventi;
2. generativo — semi, sintesi e impollinazione incrociata (materia × meccanismo);
3. critico    — doppioni, stime euristiche spiegate, controcampo;
4. operativo  — schede di cantiere ed esportazione Markdown;
5. evolutivo  — impara solo dalle valutazioni registrate da persone,
                con una quota esplorativa fissa contro l'autoconferma.

Stati epistemici R³∞ usati nei dati:
- ogni idea è POSSIBLE (una possibilità, non un risultato);
- le stime del motore sono IPOTESI e dichiarano il proprio perché;
- i conteggi del motore esponenziale sono SIMULAZIONE;
- una valutazione registrata da una persona è FATTO: il fatto è l'osservazione,
  non la qualità assoluta dell'idea.

Nessuna rete, nessun processo in background, nessuna auto-modifica.
"Quantica" è un nome concettuale: non implica calcolo quantistico.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DEFAULT_MEMORY = ROOT / "memory.json"
DEFAULT_ATLAS = ROOT / "atlante.json"
SCHEMA_VERSION = 2

TERRITORIES = {
    "GENESI": "generazione di semi concettuali",
    "CONVERGENZA": "incontro tra discipline differenti",
    "CANTIERE": "trasformazione in esperimenti o prototipi",
    "NON NECESSARIO": "esplorazione libera senza obiettivo imposto",
    "CONTROCAMPO": "ricerca di contraddizioni, rischi e alternative",
}

ESITI = {"riuscita": 1.0, "parziale": 0.5, "fallita": 0.0}
QUOTA_ESPLORATIVA = 0.25
SOGLIA_MONOCULTURA = 0.35

RISCHI_BASE = [
    "associazione superficiale",
    "sovraccarico di complessità",
    "misurare troppo presto ciò che è ancora esplorativo",
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def norm(text: str) -> str:
    """Forma canonica per confronti e identificatori: minuscole, niente punteggiatura."""
    text = re.sub(r"[^\w∞ ]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-zà-ÿ0-9∞]+", text.lower()))


def capitalize(text: str) -> str:
    return text[:1].upper() + text[1:]


# ─────────────────────────────────────────────────────────────
# Atlante: il vocabolario curato che il motore combina
# ─────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Atlas:
    campi: dict[str, dict[str, Any]]
    tabella: list[dict[str, str]]
    casella_3: list[dict[str, Any]]
    ingressi: dict[str, dict[str, Any]]
    forme: list[str]
    formati: list[str]
    semi_esempio: list[str]

    def famiglia(self, campo: str) -> str:
        return self.campi[campo]["famiglia"]


def load_atlas(path: Path = DEFAULT_ATLAS) -> Atlas:
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"Atlante non trovato: {path}")
    errors: list[str] = []
    campi = raw.get("campi", {})
    if len(campi) < 2:
        errors.append("servono almeno due campi")
    for nome, spec in campi.items():
        for chiave in ("famiglia", "parole_chiave", "lente", "materie", "meccanismi"):
            if chiave not in spec:
                errors.append(f"campo '{nome}': manca '{chiave}'")
        for m in spec.get("materie", []):
            if m.get("soglia") not in (1, 2, 3):
                errors.append(f"campo '{nome}': soglia non valida per '{m.get('nome')}'")
        for k in spec.get("meccanismi", []):
            if k.get("complessita") not in (1, 2, 3):
                errors.append(f"campo '{nome}': complessità non valida per '{k.get('testo')}'")
            if not str(k.get("testo", "")).startswith(("che ", "in cui ", "con ")):
                errors.append(f"campo '{nome}': il meccanismo deve iniziare con 'che', 'in cui' o 'con'")
    for voce in raw.get("tabella", []):
        for chiave in ("campo_materia", "campo_meccanismo"):
            if voce.get(chiave) not in campi:
                errors.append(f"tabella '{voce.get('coppia')}': campo sconosciuto '{voce.get(chiave)}'")
    for ingresso in raw.get("ingressi", {}).values():
        for d in ingresso.get("direzioni", []):
            if d.get("campo") not in campi:
                errors.append(f"ingresso '{ingresso.get('nome')}': campo sconosciuto '{d.get('campo')}'")
    if errors:
        raise SystemExit("Atlante non valido:\n- " + "\n- ".join(errors))
    return Atlas(
        campi=campi,
        tabella=raw.get("tabella", []),
        casella_3=raw.get("casella_3", []),
        ingressi={norm(k): v for k, v in raw.get("ingressi", {}).items()},
        forme=raw.get("forme", ["un laboratorio pubblico"]),
        formati=raw.get("formati", ["laboratorio"]),
        semi_esempio=raw.get("semi_esempio", []),
    )


@dataclass(frozen=True)
class Transfer:
    """Una scoperta nata in un campo (meccanismo) applicata alla materia di un altro."""
    campo_materia: str
    materia: str
    soglia: int
    campo_meccanismo: str
    meccanismo: str
    complessita: int

    @property
    def frase(self) -> str:
        return f"{capitalize(self.materia)} {self.meccanismo}"

    @property
    def chiave(self) -> str:
        return f"{self.campo_materia}|{self.materia}|{self.campo_meccanismo}|{self.meccanismo}"

    @property
    def fattibilita(self) -> float:
        return round(1 - (self.soglia + self.complessita - 2) / 4, 2)


def transfers_one_way(atlas: Atlas, materia_da: str, meccanismo_da: str) -> list[Transfer]:
    return [
        Transfer(materia_da, m["nome"], m["soglia"], meccanismo_da, k["testo"], k["complessita"])
        for m in atlas.campi[materia_da]["materie"]
        for k in atlas.campi[meccanismo_da]["meccanismi"]
    ]


def transfers(atlas: Atlas, a: str, b: str) -> list[Transfer]:
    """Tutte le impollinazioni tra due campi, in entrambe le direzioni."""
    if a == b:
        return []
    return transfers_one_way(atlas, a, b) + transfers_one_way(atlas, b, a)


def combinatorial_ceiling(atlas: Atlas) -> int:
    """Numero di combinazioni materia × meccanismo distinte che l'atlante consente."""
    total = 0
    for a, spec_a in atlas.campi.items():
        for b, spec_b in atlas.campi.items():
            if a != b:
                total += len(spec_a["materie"]) * len(spec_b["meccanismi"])
    return total


def curated_keys(atlas: Atlas) -> set[str]:
    return {
        f"{v['campo_materia']}|{v['materia']}|{v['campo_meccanismo']}|{v['meccanismo']}"
        for v in atlas.tabella
    }


def match_campi(atlas: Atlas, text: str) -> list[str]:
    w = words(text)
    return [c for c, spec in atlas.campi.items() if w & set(spec["parole_chiave"])]


# ─────────────────────────────────────────────────────────────
# Motore 1 — memoria persistente
# ─────────────────────────────────────────────────────────────

def empty_memory() -> dict[str, Any]:
    return {"version": SCHEMA_VERSION, "seeds": [], "ideas": [], "events": [], "paths": []}


def log(data: dict[str, Any], event: str, details: dict[str, Any]) -> None:
    data.setdefault("events", []).append({"event": event, "at": now(), "details": details})


def migrate(data: dict[str, Any]) -> dict[str, Any]:
    """Porta una memoria v1 allo schema v2 senza perdere nulla."""
    if data.get("version", 1) >= SCHEMA_VERSION:
        return data
    for idea in data.get("ideas", []):
        idea.setdefault("origin", "motore_v1")
        idea.setdefault("parents", [])
        idea.setdefault("evaluations", [])
        idea.setdefault("questions", [])
        idea.setdefault("epistemic", "POSSIBLE")
        if idea.get("scores") and "score_status" not in idea:
            idea["score_status"] = "CASUALE_V1"
            idea["score_basis"] = {
                "nota": "punteggi estratti a caso dalla v1 (random.uniform): non misurano nulla"
            }
    data.setdefault("paths", [])
    data["version"] = SCHEMA_VERSION
    log(data, "migrazione", {"da": 1, "a": SCHEMA_VERSION, "idee": len(data.get("ideas", []))})
    return data


def load_memory(path: Path) -> dict[str, Any]:
    if not path.exists():
        return empty_memory()
    return migrate(json.loads(path.read_text(encoding="utf-8")))


def save_memory(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def idea_id(title: str, concept: str) -> str:
    raw = json.dumps({"title": norm(title), "concept": norm(concept)}, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()[:12]


def new_idea(*, title: str, concept: str, territories: list[str], disciplines: list[str],
             origin: str, parents: list[str] | None = None, transfer: Transfer | None = None,
             scores: dict[str, float] | None = None, score_status: str = "NON_STIMATO",
             score_basis: dict[str, str] | None = None, risks: list[str] | None = None,
             next_step: str = "", questions: list[str] | None = None) -> dict[str, Any]:
    idea: dict[str, Any] = {
        "id": idea_id(title, concept),
        "title": title,
        "concept": concept,
        "territories": list(dict.fromkeys(territories)),
        "disciplines": list(dict.fromkeys(disciplines)),
        "origin": origin,
        "epistemic": "POSSIBLE",
        "parents": parents or [],
        "scores": scores or {},
        "score_status": score_status,
        "score_basis": score_basis or {},
        "risks": risks if risks is not None else list(RISCHI_BASE),
        "questions": questions or [],
        "next_step": next_step,
        "evaluations": [],
        "created_at": now(),
    }
    if transfer is not None:
        idea["transfer"] = {**asdict(transfer), "chiave": transfer.chiave}
    return idea


def memory_keys(data: dict[str, Any]) -> set[str]:
    return {i["transfer"]["chiave"] for i in data["ideas"] if i.get("transfer")}


def add_ideas(data: dict[str, Any], ideas: list[dict[str, Any]]) -> tuple[list[dict], list[dict]]:
    """Aggiunge le idee nuove e scarta i doppioni esatti (id, titolo o combinazione)."""
    ids = {i["id"] for i in data["ideas"]}
    titles = {norm(i["title"]) for i in data["ideas"]}
    keys = memory_keys(data)
    added, skipped = [], []
    for idea in ideas:
        key = idea.get("transfer", {}).get("chiave")
        if idea["id"] in ids or norm(idea["title"]) in titles or (key and key in keys):
            skipped.append(idea)
            continue
        data["ideas"].append(idea)
        ids.add(idea["id"])
        titles.add(norm(idea["title"]))
        if key:
            keys.add(key)
        added.append(idea)
    return added, skipped


def find_idea(data: dict[str, Any], ref: str) -> dict[str, Any]:
    matches = [i for i in data["ideas"] if i["id"].startswith(ref)]
    if not matches:
        raise SystemExit(f"Idea non trovata: {ref}")
    if len(matches) > 1:
        raise SystemExit(f"Riferimento ambiguo '{ref}': {', '.join(i['id'] for i in matches)}")
    return matches[0]


# ─────────────────────────────────────────────────────────────
# Motore 3 — critico (usato dal generativo, quindi definito prima)
# ─────────────────────────────────────────────────────────────

def estimate(atlas: Atlas, t: Transfer, data: dict[str, Any]) -> tuple[dict[str, float], dict[str, str]]:
    """Stime euristiche spiegate. Sono IPOTESI, non misure di qualità."""
    lontani = atlas.famiglia(t.campo_materia) != atlas.famiglia(t.campo_meccanismo)
    nell_atlante = t.chiave in curated_keys(atlas)
    in_memoria = t.chiave in memory_keys(data)
    novita = 0.4 * (1.0 if lontani else 0.3) + (0.0 if nell_atlante else 0.3) + (0.0 if in_memoria else 0.3)
    basis = {
        "novita": (
            f"famiglie {'diverse' if lontani else 'uguali'} "
            f"({atlas.famiglia(t.campo_materia)} / {atlas.famiglia(t.campo_meccanismo)}); "
            f"{'già nella tabella curata' if nell_atlante else 'non presente nella tabella curata'}; "
            f"{'già in memoria' if in_memoria else 'assente dalla memoria'}"
        ),
        "fattibilita": f"soglia della materia {t.soglia}/3, complessità del meccanismo {t.complessita}/3",
        "valore_umano": "non stimato: lo può dire solo una persona (comando valuta)",
    }
    return {"novita": round(novita, 2), "fattibilita": t.fattibilita}, basis


def counter_questions(t: Transfer | None, idea: dict[str, Any]) -> list[str]:
    if t is None:
        return [
            f"Chi resta escluso da «{idea['title']}»? Chi non ha tempo, denaro o competenze?",
            "Esiste già una versione semplice, senza tecnologia? Provare prima quella.",
            "Quale influenza esercita sulle scelte delle persone, e come la si rende visibile?",
            "Che cosa farebbe cambiare idea a chi l'ha proposta?",
        ]
    return [
        f"Chi resta escluso da {t.materia} così pensati? Chi non ha tempo, denaro o competenze?",
        f"Il contributo di {t.campo_meccanismo} è reale o decora soltanto {t.campo_materia}?",
        f"Che cosa succede se il meccanismo «{t.meccanismo}» non funziona o non viene capito?",
        "Esiste già una versione semplice, senza tecnologia? Provare prima quella.",
        "Quale influenza esercita sulle scelte delle persone, e come la si rende visibile?",
    ]


def idea_from_transfer(atlas: Atlas, t: Transfer, data: dict[str, Any], *, concept: str,
                       territories: list[str], origin: str,
                       parents: list[str] | None = None) -> dict[str, Any]:
    scores, basis = estimate(atlas, t, data)
    stub = {"title": t.frase}
    return new_idea(
        title=t.frase,
        concept=concept,
        territories=territories,
        disciplines=[t.campo_materia, t.campo_meccanismo],
        origin=origin,
        parents=parents,
        transfer=t,
        scores=scores,
        score_status="IPOTESI",
        score_basis=basis,
        questions=counter_questions(t, stub),
        next_step=(
            f"Costruire in 7 giorni la versione più semplice di «{t.frase}» con 3 partecipanti; "
            f"osservare se il meccanismo nato in {t.campo_meccanismo} cambia davvero "
            f"l'esperienza di {t.materia}."
        ),
    )


# ─────────────────────────────────────────────────────────────
# Motore 5 — evolutivo (impara solo da valutazioni umane)
# ─────────────────────────────────────────────────────────────

def learned_weights(data: dict[str, Any]) -> dict[str, dict[str, float]]:
    acc: dict[str, list[float]] = {}
    for idea in data["ideas"]:
        for ev in idea.get("evaluations", []):
            for campo in idea.get("disciplines", []):
                acc.setdefault(campo, []).append(ESITI[ev["esito"]])
    return {c: {"media": round(sum(v) / len(v), 2), "n": len(v)} for c, v in sorted(acc.items())}


def usage(atlas: Atlas, data: dict[str, Any]) -> Counter:
    counts: Counter = Counter({c: 0 for c in atlas.campi})
    for idea in data["ideas"]:
        for campo in idea.get("disciplines", []):
            if campo in atlas.campi:
                counts[campo] += 1
    return counts


def selection_weight(campo: str, learned: dict[str, dict[str, float]]) -> float:
    """Peso 1.0 senza valutazioni; fra 0.5 e 1.5 con valutazioni. Mai zero."""
    return 0.5 + learned[campo]["media"] if campo in learned else 1.0


def evolutionary_pick(atlas: Atlas, data: dict[str, Any], rng: random.Random,
                      quota: float = QUOTA_ESPLORATIVA) -> tuple[str, str, str]:
    campi = list(atlas.campi)
    if rng.random() < quota:
        use = usage(atlas, data)
        minimo = min(use[c] for c in campi)
        a = rng.choice([c for c in campi if use[c] == minimo])
        b = rng.choice([c for c in campi if atlas.famiglia(c) != atlas.famiglia(a)] or
                       [c for c in campi if c != a])
        return a, b, "esplorazione"
    learned = learned_weights(data)
    a = rng.choices(campi, weights=[selection_weight(c, learned) for c in campi])[0]
    others = [c for c in campi if c != a]
    b = rng.choices(others, weights=[selection_weight(c, learned) for c in others])[0]
    return a, b, "sfruttamento"


# ─────────────────────────────────────────────────────────────
# Motore 2 — generativo
# ─────────────────────────────────────────────────────────────

def pick_unique(pool: list[Transfer], data: dict[str, Any], count: int,
                rng: random.Random) -> list[Transfer]:
    seen = memory_keys(data)
    unique: list[Transfer] = []
    for t in sorted(set(pool), key=lambda x: x.chiave):
        if t.chiave not in seen:
            seen.add(t.chiave)
            unique.append(t)
    rng.shuffle(unique)
    return unique[:count]


def synthesize(atlas: Atlas, data: dict[str, Any], seed_a: str, seed_b: str,
               count: int, rng: random.Random) -> list[dict[str, Any]]:
    ca = match_campi(atlas, seed_a) or list(atlas.campi)
    cb = match_campi(atlas, seed_b) or list(atlas.campi)
    pool = [t for a in ca for b in cb for t in transfers(atlas, a, b)]
    if not pool:  # i due semi puntano allo stesso unico campo
        pool = [t for c in ca for other in atlas.campi for t in transfers(atlas, c, other)]
    ideas = []
    for t in pick_unique(pool, data, count, rng):
        forma = rng.choice(atlas.forme)
        concept = (
            f"Dall'incontro tra «{seed_a}» e «{seed_b}» nasce {forma}: {t.frase[0].lower()}{t.frase[1:]}. "
            f"Prende «{t.materia}» da {t.campo_materia} e vi applica un meccanismo nato in "
            f"{t.campo_meccanismo}. L'esperienza deve produrre una domanda osservabile oltre a un "
            "risultato creativo."
        )
        ideas.append(idea_from_transfer(atlas, t, data, concept=concept,
                                        territories=["GENESI", "CONVERGENZA"], origin="motore"))
    return ideas


def pollinate(atlas: Atlas, data: dict[str, Any], rng: random.Random, *, refs: list[str] | None = None,
              campi: list[str] | None = None, count: int = 8) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    info: dict[str, Any] = {}
    parents: list[str] = []
    if refs:
        ia, ib = (find_idea(data, r) for r in refs)
        parents = [ia["id"], ib["id"]]
        da = [c for c in ia["disciplines"] if c in atlas.campi]
        db = [c for c in ib["disciplines"] if c in atlas.campi]
        pairs = [(a, b) for a in da for b in db if a != b]
        if not pairs:
            raise SystemExit("Le due idee non hanno campi distinti presenti nell'atlante.")
        info = {"modo": "idee", "genitori": [ia["title"], ib["title"]]}
    elif campi:
        unknown = [c for c in campi if c not in atlas.campi]
        if unknown:
            raise SystemExit(f"Campi sconosciuti: {', '.join(unknown)}. Disponibili: {', '.join(atlas.campi)}")
        if campi[0] == campi[1]:
            raise SystemExit("Servono due campi diversi.")
        pairs = [(campi[0], campi[1])]
        info = {"modo": "campi"}
    else:
        a, b, modo = evolutionary_pick(atlas, data, rng)
        pairs = [(a, b)]
        info = {"modo": modo}
    info["coppie"] = [f"{a} + {b}" for a, b in pairs]
    pool = [t for a, b in pairs for t in transfers(atlas, a, b)]
    ideas = []
    for t in pick_unique(pool, data, count, rng):
        if parents:
            concept = (
                f"Incontro tra «{info['genitori'][0]}» e «{info['genitori'][1]}». "
                f"Un meccanismo nato in {t.campo_meccanismo} («{t.meccanismo}») diventa "
                f"un'invenzione per {t.campo_materia}: {t.frase[0].lower()}{t.frase[1:]}."
            )
        else:
            concept = (
                f"Impollinazione tra {t.campo_materia} e {t.campo_meccanismo}: un meccanismo nato in "
                f"{t.campo_meccanismo} («{t.meccanismo}») diventa un'invenzione per {t.campo_materia}: "
                f"{t.frase[0].lower()}{t.frase[1:]}."
            )
        ideas.append(idea_from_transfer(atlas, t, data, concept=concept, territories=["CONVERGENZA"],
                                        origin="motore", parents=parents))
    return ideas, info


def curated_example(atlas: Atlas) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    seeds = [{"text": s, "territory": "GENESI", "source": "utente", "created_at": now()}
             for s in atlas.semi_esempio]
    ideas = []
    for voce in atlas.casella_3:
        idea = new_idea(
            title=voce["titolo"],
            concept=voce["concetto"],
            territories=voce.get("territori", ["GENESI"]),
            disciplines=voce.get("campi", []),
            origin="curato",
            risks=list(RISCHI_BASE) + voce.get("rischi", []),
            next_step="Scegliere un'altra idea e impollinarla con questa (comando impollina).",
        )
        idea["questions"] = counter_questions(None, idea)
        idea["casella"] = 3
        idea["numero"] = voce.get("numero")
        ideas.append(idea)
    return seeds, ideas


def table_check(atlas: Atlas) -> list[dict[str, Any]]:
    """Verifica che il motore ritrovi ogni voce della tabella curata e mostri cosa aggiunge."""
    rows = []
    for voce in atlas.tabella:
        pool = transfers(atlas, voce["campo_materia"], voce["campo_meccanismo"])
        key = f"{voce['campo_materia']}|{voce['materia']}|{voce['campo_meccanismo']}|{voce['meccanismo']}"
        found = next((t for t in pool if t.chiave == key), None)
        altre = [t.frase for t in pool if t.chiave != key]
        rows.append({
            "coppia": voce["coppia"],
            "invenzione_curata": voce["invenzione"],
            "ritrovata": found is not None,
            "frase_del_motore": found.frase if found else None,
            "combinazioni_della_coppia": len(pool),
            "altre_proposte": altre[:3],
        })
    return rows


# ─────────────────────────────────────────────────────────────
# NeuroImmersione — esplorazione da un punto di ingresso
# ─────────────────────────────────────────────────────────────

def entry_rng(entry: str) -> random.Random:
    return random.Random(int(hashlib.sha256(norm(entry).encode()).hexdigest()[:12], 16))


def explore(atlas: Atlas, entry: str) -> dict[str, Any]:
    key = norm(entry)
    if key in atlas.ingressi:
        cur = atlas.ingressi[key]
        return {
            "ingresso": cur["nome"],
            "lezione": cur.get("lezione"),
            "fonte": "curato",
            "direzioni": [dict(d) for d in cur["direzioni"]],
            "creazione": dict(cur["creazione"]),
        }
    rng = entry_rng(entry)
    campi = list(atlas.campi)
    rng.shuffle(campi)
    chosen: list[str] = []
    for c in campi:  # prima una direzione per famiglia, poi il resto
        if atlas.famiglia(c) not in {atlas.famiglia(x) for x in chosen}:
            chosen.append(c)
        if len(chosen) == 4:
            break
    direzioni = [{"campo": c, "tema": atlas.campi[c]["lente"]} for c in chosen]
    formati = rng.sample(atlas.formati, 3)
    return {
        "ingresso": entry,
        "lezione": None,
        "fonte": "generato da modelli di domanda: i contenuti vanno cercati su fonti verificate",
        "direzioni": direzioni,
        "creazione": {
            "titolo": f"{capitalize(entry)}: un percorso tra {chosen[0]} e {chosen[-1]}",
            "forma": formati[0],
            "accompagnamenti": formati[1:],
        },
    }


def paths_for(data: dict[str, Any], entry: str) -> list[dict[str, Any]]:
    return [p for p in data.get("paths", []) if norm(p["ingresso"]) == norm(entry)]


def elsewhere(atlas: Atlas, data: dict[str, Any], esplorazione: dict[str, Any]) -> dict[str, Any]:
    """Il salto: un campo della famiglia meno visitata, fuori dalle direzioni proposte."""
    visited: Counter = Counter({f: 0 for f in {s["famiglia"] for s in atlas.campi.values()}})
    for p in data.get("paths", []):
        if p.get("campo") in atlas.campi:
            visited[atlas.famiglia(p["campo"])] += 1
    proposte = {d["campo"] for d in esplorazione["direzioni"]}
    for d in proposte:
        visited[atlas.famiglia(d)] += 1
    candidati = [c for c in atlas.campi if c not in proposte]
    minimo = min(visited[atlas.famiglia(c)] for c in candidati)
    lontani = sorted(c for c in candidati if visited[atlas.famiglia(c)] == minimo)
    campo = entry_rng(esplorazione["ingresso"] + str(len(data.get("paths", [])))).choice(lontani)
    return {
        "campo": campo,
        "famiglia": atlas.famiglia(campo),
        "domanda": f"{esplorazione['ingresso']}: {atlas.campi[campo]['lente']}",
        "perche": f"la famiglia «{atlas.famiglia(campo)}» è la meno presente nei tuoi percorsi e nelle direzioni proposte",
    }


# ─────────────────────────────────────────────────────────────
# Motore esponenziale — SIMULAZIONE
# ─────────────────────────────────────────────────────────────

def simulate(atlas: Atlas, caselle: int, rng: random.Random) -> dict[str, Any]:
    campi = list(atlas.campi)
    ceiling = combinatorial_ceiling(atlas)

    def random_transfer() -> Transfer:
        a, b = rng.sample(campi, 2)
        return rng.choice(transfers_one_way(atlas, a, b))

    def children(p: Transfer) -> list[Transfer]:
        c1 = rng.choice([c for c in campi if c != p.campo_materia])
        k = rng.choice(atlas.campi[c1]["meccanismi"])
        c2 = rng.choice([c for c in campi if c != p.campo_meccanismo])
        m = rng.choice(atlas.campi[c2]["materie"])
        return [
            Transfer(p.campo_materia, p.materia, p.soglia, c1, k["testo"], k["complessita"]),
            Transfer(c2, m["nome"], m["soglia"], p.campo_meccanismo, p.meccanismo, p.complessita),
        ]

    seen: set[str] = set()
    rows = []
    current = [random_transfer(), random_transfer()]
    for k in range(1, caselle + 1):
        if k > 1:
            current = [c for p in previous for c in children(p)]
        new: list[Transfer] = []
        for t in current:
            if t.chiave not in seen:
                seen.add(t.chiave)
                new.append(t)
        filtro = [t for t in new if t.fattibilita >= 0.5
                  and atlas.famiglia(t.campo_materia) != atlas.famiglia(t.campo_meccanismo)]
        rows.append({
            "casella": k,
            "teoriche": 2 ** k,
            "cumulativo_teorico": 2 ** (k + 1) - 2,
            "generate": len(current),
            "nuove_uniche": len(new),
            "doppioni": len(current) - len(new),
            "superano_filtro": len(filtro),
            "cumulativo_unico": len(seen),
        })
        previous = new or current
    saturazione = next((k for k in range(1, 64) if 2 ** (k + 1) - 2 > ceiling), None)
    return {"caselle": rows, "tetto_combinatorio": ceiling, "casella_di_saturazione": saturazione}


# ─────────────────────────────────────────────────────────────
# Motore 4 — operativo
# ─────────────────────────────────────────────────────────────

def workshop(idea: dict[str, Any]) -> dict[str, Any]:
    return {
        "nome": f"Cantiere: {idea['title']}",
        "ipotesi": idea["concept"],
        "durata": "7 giorni",
        "materiali": ["diario versionato", f"campi coinvolti: {', '.join(idea['disciplines']) or 'da scegliere'}",
                      "3 partecipanti", "criterio di successo dichiarato", "registro degli errori"],
        "passi": [
            "formulare una domanda verificabile",
            "costruire un prototipo minimo senza automazione nascosta",
            "osservare gli effetti e non solo gli output",
            "raccogliere un controcampo indipendente",
            "registrare l'esito con il comando valuta",
            "decidere se iterare, archiviare o lasciare l'idea nel territorio NON NECESSARIO",
        ],
        "domande_di_controcampo": idea.get("questions") or counter_questions(None, idea),
        "stop_condition": ("interrompere se emergono rischi non compresi, raccolta dati non necessaria "
                           "o pressione indebita sui partecipanti"),
    }


def workshop_markdown(plan: dict[str, Any]) -> str:
    out = [f"# {plan['nome']}", "", f"**Ipotesi.** {plan['ipotesi']}", "", f"**Durata.** {plan['durata']}", "",
           "## Materiali", *[f"- {m}" for m in plan["materiali"]], "",
           "## Passi", *[f"{i}. {p}" for i, p in enumerate(plan["passi"], 1)], "",
           "## Domande di controcampo", *[f"- {q}" for q in plan["domande_di_controcampo"]], "",
           f"**Condizione di arresto.** {plan['stop_condition']}", ""]
    return "\n".join(out)


def memory_markdown(data: dict[str, Any]) -> str:
    out = ["# Scacchiera Quantica — memoria", "", f"Esportata il {now()[:10]}. Schema v{data['version']}.", ""]
    out += ["## Semi", *[f"- {s['text']} ({s['territory']})" for s in data["seeds"]], ""]
    for territorio, desc in TERRITORIES.items():
        ideas = [i for i in data["ideas"] if territorio in i["territories"]]
        if not ideas:
            continue
        out += [f"## {territorio} — {desc}", ""]
        for i in ideas:
            out.append(f"### {i['title']}")
            out.append(f"`{i['id']}` · origine: {i.get('origin', '?')} · campi: {', '.join(i['disciplines'])}")
            out.append("")
            out.append(i["concept"])
            if i.get("scores") and territorio != "NON NECESSARIO":
                stime = ", ".join(f"{k} {v}" for k, v in i["scores"].items())
                out.append(f"\nStime ({i.get('score_status')}): {stime}")
            for ev in i.get("evaluations", []):
                out.append(f"\nValutazione umana {ev['at'][:10]}: {ev['esito']}"
                           + (f" — {ev['nota']}" if ev.get("nota") else ""))
            out.append("")
    return "\n".join(out)


# ─────────────────────────────────────────────────────────────
# Controcampo sulla memoria intera: segnali di autoconferma
# ─────────────────────────────────────────────────────────────

def audit(atlas: Atlas, data: dict[str, Any]) -> list[dict[str, str]]:
    ideas = data["ideas"]
    signals: list[dict[str, str]] = []

    def add(nome: str, ok: bool, dettaglio: str) -> None:
        signals.append({"segnale": nome, "stato": "OK" if ok else "ATTENZIONE", "dettaglio": dettaglio})

    if not ideas:
        add("memoria", False, "nessuna idea in memoria: niente da mettere in discussione")
        return signals
    use = usage(atlas, data)
    totale = sum(use.values()) or 1
    top, n_top = use.most_common(1)[0]
    add("monocultura", n_top / totale <= SOGLIA_MONOCULTURA,
        f"il campo più presente è «{top}» con il {round(100 * n_top / totale)}% delle presenze")
    famiglie_usate = {atlas.famiglia(c) for c, n in use.items() if n}
    mancanti = sorted({s["famiglia"] for s in atlas.campi.values()} - famiglie_usate)
    add("famiglie mai toccate", not mancanti, ", ".join(mancanti) if mancanti else "tutte presenti")
    valutate = [i for i in ideas if i.get("evaluations")]
    add("verifica umana", bool(valutate),
        f"valutate da una persona: {len(valutate)} su {len(ideas)}; le altre stime restano IPOTESI")
    libere = [i for i in ideas if "NON NECESSARIO" in i["territories"]]
    add("NON NECESSARIO", bool(libere),
        f"idee nel territorio: {len(libere)}"
        + ("" if libere else " — la scacchiera sta conservando solo ciò che sembra utile"))
    casuali = [i for i in ideas if i.get("score_status") == "CASUALE_V1"]
    add("punteggi casuali v1", not casuali,
        f"idee con punteggi estratti a caso dalla v1: {len(casuali)}" if casuali else "nessuno")
    motore = [i for i in ideas if str(i.get("origin", "")).startswith("motore")]
    curate = [i for i in ideas if i.get("origin") == "curato"]
    add("voci umane", bool(curate) or not motore,
        f"idee curate da persone: {len(curate)}; generate dal motore: {len(motore)}")
    learned = learned_weights(data)
    recenti = [c for i in motore[-10:] for c in i["disciplines"]]
    if learned and recenti:
        preferito = max(learned, key=lambda c: learned[c]["media"])
        quota = recenti.count(preferito) / len(recenti)
        add("autoconferma evolutiva", quota <= 0.5,
            f"il campo meglio valutato («{preferito}») compare nel {round(100 * quota)}% delle ultime idee")
    return signals


# ─────────────────────────────────────────────────────────────
# Uscita testuale
# ─────────────────────────────────────────────────────────────

def emit(args: argparse.Namespace, payload: Any, text: str) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2) if args.json else text)


def short(idea: dict[str, Any]) -> str:
    return idea["id"][:8]


def render_idea(idea: dict[str, Any], hide_scores: bool = False) -> str:
    lines = [f"  [{short(idea)}] {idea['title']}"]
    meta = f"      {', '.join(idea['disciplines'])} · {idea.get('origin', '?')}"
    if idea.get("scores") and not hide_scores and "NON NECESSARIO" not in idea["territories"]:
        meta += " · " + ", ".join(f"{k} {v}" for k, v in idea["scores"].items())
        meta += f" ({idea.get('score_status')})"
    if idea.get("evaluations"):
        meta += f" · valutazioni umane: {len(idea['evaluations'])}"
    lines.append(meta)
    return "\n".join(lines)


def render_ideas(title: str, ideas: list[dict[str, Any]], skipped: list[dict[str, Any]]) -> str:
    out = [title]
    out += [render_idea(i) for i in ideas] or ["  (nessuna idea nuova)"]
    if skipped:
        out.append(f"  {len(skipped)} doppioni scartati.")
    return "\n".join(out)


# ─────────────────────────────────────────────────────────────
# Comandi
# ─────────────────────────────────────────────────────────────

def cmd_seed(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    seed = {"text": args.text, "territory": args.territory, "source": "utente", "created_at": now()}
    data["seeds"].append(seed)
    log(data, "seed_added", seed)
    campi = match_campi(atlas, args.text)
    emit(args, seed, f"Seme aggiunto in {args.territory}: «{args.text}»\n"
         f"Campi riconosciuti: {', '.join(campi) or 'nessuno (il motore sceglierà a caso)'}")
    return True


def cmd_example(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    seeds, ideas = curated_example(atlas)
    known = {norm(s["text"]) for s in data["seeds"]}
    new_seeds = [s for s in seeds if norm(s["text"]) not in known]
    data["seeds"].extend(new_seeds)
    added, skipped = add_ideas(data, ideas)
    log(data, "esempio_caricato", {"semi": len(new_seeds), "idee": len(added)})
    text = [f"Semi: {', '.join('«' + s + '»' for s in atlas.semi_esempio)}",
            render_ideas("Casella 3 — otto possibilità (curate da una persona):", added, skipped)]
    emit(args, {"seeds": new_seeds, "ideas": added, "doppioni": len(skipped)}, "\n".join(text))
    return True


def cmd_synthesize(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    if len(data["seeds"]) < 2:
        raise SystemExit('Servono almeno due semi. Usa: seme "testo" (oppure: esempio)')
    a, b = data["seeds"][-2:]
    ideas = synthesize(atlas, data, a["text"], b["text"], args.count, random.Random(args.seed))
    if args.counterpoint:
        for i in ideas:
            i["territories"].append("CONTROCAMPO")
    added, skipped = add_ideas(data, ideas)
    log(data, "synthesis", {"seed_ids": [a["created_at"], b["created_at"]], "count": len(added),
                            "counterpoint": args.counterpoint, "rng_seed": args.seed})
    emit(args, added, render_ideas(f"Sintesi di «{a['text']}» × «{b['text']}»:", added, skipped))
    return True


def cmd_pollinate(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    if args.ids and len(args.ids) != 2:
        raise SystemExit("Indica due idee (id o prefisso), oppure --campi A B.")
    ideas, info = pollinate(atlas, data, random.Random(args.seed), refs=args.ids or None,
                            campi=args.campi, count=args.count)
    added, skipped = add_ideas(data, ideas)
    log(data, "impollinazione", {**info, "count": len(added), "rng_seed": args.seed})
    head = f"Impollinazione ({info['modo']}): {'; '.join(info['coppie'][:4])}"
    if info.get("genitori"):
        head += f"\n  da «{info['genitori'][0]}» × «{info['genitori'][1]}»"
    emit(args, {"info": info, "ideas": added}, render_ideas(head, added, skipped))
    return True


def cmd_table(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    rows = table_check(atlas)
    out = ["Impollinazione incrociata — la tabella curata, ritrovata dal motore:", ""]
    for r in rows:
        mark = "✓" if r["ritrovata"] else "✗"
        out.append(f"{mark} {r['coppia']}: {r['invenzione_curata']}")
        if r["ritrovata"]:
            out.append(f"    motore: {r['frase_del_motore']}")
        out.append(f"    la stessa coppia ne offre altre {r['combinazioni_della_coppia'] - 1}, ad esempio:")
        out += [f"      · {p}" for p in r["altre_proposte"]]
    trovate = sum(r["ritrovata"] for r in rows)
    out += ["", f"{trovate}/{len(rows)} voci ritrovate. Tetto dell'atlante: "
            f"{combinatorial_ceiling(atlas)} combinazioni materia × meccanismo."]
    emit(args, rows, "\n".join(out))
    return False


def cmd_explore(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    esp = explore(atlas, args.ingresso)
    past = paths_for(data, args.ingresso)
    rifiutato = any(p["azione"] == "rifiuta" for p in past)
    out = [f"Punto di ingresso: {esp['ingresso']}"]
    if esp.get("lezione"):
        out.append(f"Lezione: {esp['lezione']}")
    payload: dict[str, Any] = {"esplorazione": esp}
    changed = False

    if args.approfondisci:
        campi = [d["campo"] for d in esp["direzioni"]]
        if args.approfondisci not in campi:
            raise SystemExit(f"Direzione non proposta: {args.approfondisci}. Scegli tra: {', '.join(campi)}")
        pool = [t for c in campi if c != args.approfondisci for t in transfers(atlas, args.approfondisci, c)]
        t = pick_unique(pool, data, 1, entry_rng(args.ingresso + args.approfondisci))
        nuove: list[dict[str, Any]] = []
        if t:
            concept = (f"Nata esplorando {esp['ingresso']} nella direzione {args.approfondisci}. "
                       f"{t[0].frase}.")
            nuove, _ = add_ideas(data, [idea_from_transfer(atlas, t[0], data, concept=concept,
                                                           territories=["GENESI", "CONVERGENZA"],
                                                           origin="esplora")])
        data["paths"].append({"at": now(), "ingresso": esp["ingresso"], "azione": "approfondisci",
                              "campo": args.approfondisci})
        tema = next(d["tema"] for d in esp["direzioni"] if d["campo"] == args.approfondisci)
        out += [f"Approfondisci → {args.approfondisci}: {tema}"]
        out += [render_ideas("Nuova possibilità nata dal percorso:", nuove, [])]
        payload["nuove_idee"] = nuove
        changed = True
    elif args.rifiuta:
        data["paths"].append({"at": now(), "ingresso": esp["ingresso"], "azione": "rifiuta"})
        out.append("Suggerimenti rifiutati. La scacchiera non insiste e non li riproporrà per questo ingresso.")
        changed = True
    elif args.altrove:
        salto = elsewhere(atlas, data, esp)
        data["paths"].append({"at": now(), "ingresso": esp["ingresso"], "azione": "altrove",
                              "campo": salto["campo"]})
        out += [f"Altrove → {salto['campo']} ({salto['famiglia']})", f"  {salto['domanda']}",
                f"  Perché: {salto['perche']}."]
        payload["altrove"] = salto
        changed = True
    elif rifiutato:
        out.append("Hai già rifiutato i suggerimenti per questo ingresso: non vengono riproposti.")
        out.append("Puoi sempre chiedere --altrove.")
        payload["esplorazione"] = {"ingresso": esp["ingresso"], "rifiutato": True}
    else:
        out.append(f"La scacchiera propone {len(esp['direzioni'])} direzioni ({esp['fonte']}):")
        out += [f"  · {d['campo']}: {d['tema']}" for d in esp["direzioni"]]
        c = esp["creazione"]
        out.append(f"Nuova creazione: {c['titolo']} — {c['forma']}, con {', '.join(c['accompagnamenti'])}.")
        out.append("Puoi scegliere: --approfondisci CAMPO · --rifiuta · --altrove")
    if changed:
        out.append("Il percorso resta solo in questo file locale; «dimentica» lo cancella.")
        log(data, "esplorazione", {"ingresso": esp["ingresso"], "azione": data["paths"][-1]["azione"]})
    emit(args, payload, "\n".join(out))
    return changed


def cmd_simulate(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    sim = simulate(atlas, args.caselle, random.Random(args.seed))
    head = (f"{'casella':>7} {'teoriche':>9} {'cumul.teor.':>11} {'generate':>9} "
            f"{'nuove':>6} {'doppioni':>9} {'filtro':>7} {'cumul.reale':>11}")
    out = [f"Motore esponenziale — SIMULAZIONE (seed {args.seed})", head]
    for r in sim["caselle"]:
        out.append(f"{r['casella']:>7} {r['teoriche']:>9} {r['cumulativo_teorico']:>11} {r['generate']:>9} "
                   f"{r['nuove_uniche']:>6} {r['doppioni']:>9} {r['superano_filtro']:>7} {r['cumulativo_unico']:>11}")
    out += [
        "",
        f"Tetto dell'atlante (calcolato): {sim['tetto_combinatorio']} combinazioni distinte.",
        f"Il conteggio teorico supera il tetto alla casella {sim['casella_di_saturazione']}.",
        "Teoriche: raddoppio puro, senza doppioni né filtri. Reali: ogni idea nuova genera due figlie;",
        "i doppioni non generano. «Filtro» = fattibilità stimata ≥ 0.5 e campi di famiglie diverse.",
        "Nessuna di queste idee è stata elaborata o valutata: sono SIMULAZIONE, non risultati.",
    ]
    emit(args, sim, "\n".join(out))
    return False


def cmd_workshop(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    idea = find_idea(data, args.id)
    plan = workshop(idea)
    if "CANTIERE" not in idea["territories"]:
        idea["territories"].append("CANTIERE")
    log(data, "workshop_created", {"idea_id": idea["id"]})
    if args.md:
        Path(args.md).write_text(workshop_markdown(plan), encoding="utf-8")
    text = workshop_markdown(plan) + (f"\nScritto in {args.md}" if args.md else "")
    emit(args, plan, text)
    return True


def cmd_free(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    idea = find_idea(data, args.id)
    if "NON NECESSARIO" not in idea["territories"]:
        idea["territories"].append("NON NECESSARIO")
    idea["libera_perche"] = args.motivo or "nessun motivo richiesto"
    log(data, "liberata", {"idea_id": idea["id"], "motivo": idea["libera_perche"]})
    emit(args, idea, f"«{idea['title']}» è nel territorio NON NECESSARIO.\n"
         "Qui non viene classificata per utilità e non viene mai scartata.")
    return True


def cmd_evaluate(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    idea = find_idea(data, args.id)
    ev = {"at": now(), "esito": args.esito, "valore": args.valore, "nota": args.nota,
          "epistemic": "FATTO", "significato": "osservazione registrata da una persona"}
    idea.setdefault("evaluations", []).append(ev)
    log(data, "valutazione", {"idea_id": idea["id"], "esito": args.esito})
    emit(args, ev, f"Valutazione registrata per «{idea['title']}»: {args.esito}"
         + (f", valore {args.valore}/5" if args.valore else "")
         + ".\nIl motore evolutivo ne terrà conto (comando evolvi).")
    return True


def cmd_counterpoint(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    if args.id:
        idea = find_idea(data, args.id)
        t = Transfer(**{k: v for k, v in idea["transfer"].items() if k != "chiave"}) if idea.get("transfer") else None
        idea["questions"] = counter_questions(t, idea)
        if "CONTROCAMPO" not in idea["territories"]:
            idea["territories"].append("CONTROCAMPO")
        log(data, "controcampo", {"idea_id": idea["id"]})
        emit(args, idea["questions"], f"Controcampo su «{idea['title']}»:\n"
             + "\n".join(f"  ? {q}" for q in idea["questions"]))
        return True
    signals = audit(atlas, data)
    out = ["Controcampo sulla memoria — segnali di autoconferma:"]
    out += [f"  [{s['stato']:^10}] {s['segnale']}: {s['dettaglio']}" for s in signals]
    emit(args, signals, "\n".join(out))
    return False


def cmd_evolve(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    learned = learned_weights(data)
    use = usage(atlas, data)
    payload = {"pesi": {c: selection_weight(c, learned) for c in atlas.campi}, "appreso": learned,
               "uso": dict(use), "quota_esplorativa": QUOTA_ESPLORATIVA}
    out = ["Motore evolutivo — impara solo da valutazioni umane registrate.",
           f"Quota esplorativa fissa: {int(QUOTA_ESPLORATIVA * 100)}% delle scelte va ai campi meno usati.", ""]
    if not learned:
        out.append("Nessuna valutazione ancora: tutti i campi hanno lo stesso peso (1.0).")
    else:
        out.append(f"{'campo':<26} {'peso':>5} {'media':>6} {'n':>3} {'uso':>4}")
        for c in sorted(atlas.campi, key=lambda c: -selection_weight(c, learned)):
            if c in learned:
                out.append(f"{c:<26} {selection_weight(c, learned):>5.2f} {learned[c]['media']:>6} "
                           f"{learned[c]['n']:>3} {use[c]:>4}")
        out.append("Gli altri campi restano a 1.0. Nessun peso scende mai a zero.")
    emit(args, payload, "\n".join(out))
    return False


def cmd_list(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    payload = {"territories": TERRITORIES, "seeds": data["seeds"], "ideas": data["ideas"],
               "events": data["events"][-10:]}
    out = ["Scacchiera Quantica — memoria", "", "Semi:"]
    out += [f"  · {s['text']}" for s in data["seeds"]] or ["  (nessuno)"]
    for territorio, desc in TERRITORIES.items():
        ideas = [i for i in data["ideas"] if territorio in i["territories"]]
        out += ["", f"{territorio} — {desc} ({len(ideas)})"]
        out += [render_idea(i, hide_scores=territorio == "NON NECESSARIO") for i in ideas]
    out += ["", f"Eventi registrati: {len(data['events'])} · percorsi di esplorazione: {len(data.get('paths', []))}"]
    emit(args, payload, "\n".join(out))
    return False


def cmd_export(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    Path(args.md).write_text(memory_markdown(data), encoding="utf-8")
    log(data, "esportazione", {"file": str(args.md)})
    emit(args, {"file": str(args.md)}, f"Memoria esportata in {args.md}")
    return True


def cmd_forget(args: argparse.Namespace, atlas: Atlas, data: dict[str, Any]) -> bool:
    n = len(data.get("paths", []))
    data["paths"] = []
    for e in data["events"]:
        if e["event"] == "esplorazione":
            e["details"] = {"cancellato": True}
    log(data, "percorsi_cancellati", {"quanti": n})
    emit(args, {"cancellati": n}, f"Cancellati {n} percorsi di esplorazione.")
    return True


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Scacchiera Quantica v2: laboratorio creativo locale, trasparente e interrompibile")
    p.add_argument("--memoria", "--memory", dest="memory",
                   default=os.environ.get("SCACCHIERA_MEMORY", str(DEFAULT_MEMORY)))
    p.add_argument("--atlante", default=str(DEFAULT_ATLAS))
    p.add_argument("--json", action="store_true", help="uscita JSON invece del testo")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("seme", aliases=["seed"], help="aggiunge un seme")
    s.add_argument("text")
    s.add_argument("--territorio", "--territory", dest="territory", default="GENESI", choices=list(TERRITORIES))
    s.set_defaults(func=cmd_seed)

    s = sub.add_parser("esempio", help="carica i due semi e le otto idee curate della casella 3")
    s.set_defaults(func=cmd_example)

    s = sub.add_parser("sintetizza", aliases=["synthesize"], help="combina gli ultimi due semi")
    s.add_argument("--count", type=int, default=8)
    s.add_argument("--seed", type=int, default=42, help="seed riproducibile")
    s.add_argument("--controcampo", "--counterpoint", dest="counterpoint", action="store_true")
    s.set_defaults(func=cmd_synthesize)

    s = sub.add_parser("impollina", help="impollinazione incrociata tra due idee o due campi")
    s.add_argument("ids", nargs="*", help="due id (o prefissi) di idee")
    s.add_argument("--campi", nargs=2, metavar=("A", "B"))
    s.add_argument("--count", type=int, default=8)
    s.add_argument("--seed", type=int, default=42)
    s.set_defaults(func=cmd_pollinate)

    s = sub.add_parser("tabella", help="verifica che il motore ritrovi la tabella curata")
    s.set_defaults(func=cmd_table)

    s = sub.add_parser("esplora", help="NeuroImmersione: direzioni da un punto di ingresso")
    s.add_argument("ingresso")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--approfondisci", metavar="CAMPO")
    g.add_argument("--rifiuta", action="store_true")
    g.add_argument("--altrove", action="store_true")
    s.set_defaults(func=cmd_explore)

    s = sub.add_parser("simula", help="motore esponenziale: teoria contro realtà")
    s.add_argument("--caselle", type=int, default=4, choices=range(1, 41), metavar="1-40")
    s.add_argument("--seed", type=int, default=42)
    s.set_defaults(func=cmd_simulate)

    s = sub.add_parser("cantiere", aliases=["workshop"], help="scheda di cantiere per un'idea")
    s.add_argument("id")
    s.add_argument("--md", help="scrive la scheda anche in un file Markdown")
    s.set_defaults(func=cmd_workshop)

    s = sub.add_parser("libera", help="sposta un'idea nel territorio NON NECESSARIO")
    s.add_argument("id")
    s.add_argument("--motivo")
    s.set_defaults(func=cmd_free)

    s = sub.add_parser("valuta", help="registra una valutazione umana")
    s.add_argument("id")
    s.add_argument("--esito", required=True, choices=list(ESITI))
    s.add_argument("--valore", type=int, choices=range(1, 6), metavar="1-5")
    s.add_argument("--nota")
    s.set_defaults(func=cmd_evaluate)

    s = sub.add_parser("controcampo", help="domande contrarie su un'idea, o segnali di autoconferma")
    s.add_argument("id", nargs="?")
    s.set_defaults(func=cmd_counterpoint)

    s = sub.add_parser("evolvi", help="mostra cosa ha imparato il motore evolutivo")
    s.set_defaults(func=cmd_evolve)

    s = sub.add_parser("mostra", aliases=["list"], help="mostra memoria, idee ed eventi")
    s.set_defaults(func=cmd_list)

    s = sub.add_parser("esporta", help="esporta la memoria in Markdown")
    s.add_argument("--md", required=True)
    s.set_defaults(func=cmd_export)

    s = sub.add_parser("dimentica", help="cancella i percorsi di esplorazione registrati")
    s.set_defaults(func=cmd_forget)
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    atlas = load_atlas(Path(args.atlante))
    memory = Path(args.memory)
    data = load_memory(memory)
    migrated = any(e["event"] == "migrazione" for e in data["events"][-1:])
    if args.func(args, atlas, data) or migrated:
        save_memory(memory, data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
