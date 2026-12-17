"""
============================================================
SDQ-1 — ponte_telegram.py
Collega il motore autonomo al bot Telegram di Claudio.

Due direzioni:
  • motore → Claudio : quando un obiettivo diventa PROPOSTA, invia un
    messaggio su Telegram con l'id e come approvarlo.
  • Claudio → motore : legge `bot/inbox.jsonl` (già filtrato sulla sola chat
    di Claudio dal ponte) e applica le approvazioni al motore.

Riusa l'infrastruttura esistente: `bot/pubblica_telegram.py` per inviare,
`bot/inbox.jsonl` (popolato da `bot/raffaello_ponte.py`) per ricevere.

Autenticazione: ogni voce in inbox.jsonl proviene dalla chat di Claudio
(il ponte scarta tutto il resto), quindi un'approvazione letta qui È di Claudio.

Senza credenziali Telegram l'invio degrada in silenzio (ritorna False): il
motore continua a funzionare, le proposte restano nel resoconto.
Dipendenze: motore_autonomo.py; bot/pubblica_telegram.py (opzionale, per inviare).
© Claudio Terzi
============================================================
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
from pathlib import Path

log = logging.getLogger("ponte-telegram")

_RADICE = Path(__file__).resolve().parent.parent.parent      # repo/
INBOX_DEFAULT = _RADICE / "bot" / "inbox.jsonl"
PUNTATORE_DEFAULT = _RADICE / "bot" / ".approvazioni_lette"

# "approvo OB-AB12CD", "/approva ob-ab12cd", "ok OB-AB12CD" → approva
_RE_APPROVA = re.compile(r"\b(?:approv\w*|/approva|ok)\b", re.IGNORECASE)
_RE_RIFIUTA = re.compile(r"\b(?:rifiut\w*|/rifiuta|nego|no)\b", re.IGNORECASE)
_RE_OBID = re.compile(r"OB-[0-9A-Fa-f]{6}", re.IGNORECASE)


# ---------- motore → Claudio ----------

def notifica_proposta(ob) -> bool:
    """Avvisa Claudio su Telegram di una nuova proposta. True se inviato."""
    testo = (f"🔵 PROPOSTA {ob.id}\n"
             f"{ob.descrizione or ob.azione}\n"
             f"(capacità: {ob.capacita} · azione: {ob.azione})\n\n"
             f"Per approvare, rispondi:  approvo {ob.id}")
    try:
        if str(_RADICE) not in sys.path:
            sys.path.insert(0, str(_RADICE))
        from bot import pubblica_telegram  # import tardivo: opzionale
        pubblica_telegram.invia(testo, titolo="Motore autonomo — serve il tuo sì")
        log.info("proposta %s notificata su Telegram", ob.id)
        return True
    except Exception as e:  # noqa: BLE001 — niente credenziali/rete: si prosegue
        log.info("notifica Telegram non inviata (%s): %s", ob.id, e)
        return False


# ---------- Claudio → motore ----------

def _voci_inbox(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out: list[dict] = []
    for riga in path.read_text(encoding="utf-8").splitlines():
        riga = riga.strip()
        if riga:
            try:
                out.append(json.loads(riga))
            except json.JSONDecodeError:
                continue
    return out


def approvazioni_da_inbox(path: Path | None = None) -> tuple[set[str], set[str]]:
    """Ritorna (approvati, rifiutati): gli id OB citati da Claudio con una
    parola di approvazione / rifiuto. Gli id sono normalizzati in maiuscolo."""
    approvati: set[str] = set()
    rifiutati: set[str] = set()
    for voce in _voci_inbox(path or INBOX_DEFAULT):
        testo = str(voce.get("testo", ""))
        ids = {m.upper() for m in _RE_OBID.findall(testo)}
        if not ids:
            continue
        if _RE_RIFIUTA.search(testo):
            rifiutati |= ids
        elif _RE_APPROVA.search(testo):
            approvati |= ids
    return approvati, rifiutati


async def sincronizza(motore, path: Path | None = None) -> list[str]:
    """Legge l'inbox e applica al motore le approvazioni di Claudio.
    Ritorna gli id appena applicati."""
    approvati, _rifiutati = approvazioni_da_inbox(path)
    if not approvati:
        return []
    return await motore.applica_approvazioni(approvati)


def collega(motore, path: Path | None = None):
    """Aggancia il ponte al motore: imposta la notifica delle proposte e
    ritorna un callable `prima_di_ogni_ciclo` da passare a esegui/avvia_autonomo."""
    motore.notificatore = notifica_proposta

    async def _prima():
        applicati = await sincronizza(motore, path)
        if applicati:
            log.info("[ponte] approvazioni da Telegram applicate: %s", applicati)

    return _prima
