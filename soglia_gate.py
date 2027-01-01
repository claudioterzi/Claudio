"""Soglia: controllo server-side dell'accesso ai contenuti riservati del Canone Alpha.

Regole (CLAUDE.md, decisione di Claudio del 10/09/2026):
- il proprietario è riconosciuto dal server (firma Telegram o sessione privata);
- un invito ospite valido (hash nel codice) apre solo la lettura, non il catalogo;
- nessun controllo JavaScript o localStorage conta come protezione.

Questo modulo NON sostituisce la chiusura dei percorsi statici in /public
(vedi vercel.json): finché i file restano serviti direttamente, il blocco è parziale.
"""
from __future__ import annotations

from flask import jsonify, redirect, request

from site_owner_auth import COOKIE, browser_owner, site_owner

PAGINE_ALPHA = {
    "alpha.html",
    "tarocchi-alpha.html",
    "tarocchi-manuale-alpha.html",
    "tarocchi-raffaello.html",
}


def invito_da_richiesta() -> str:
    """Invito ospite dalla query o dal corpo JSON, se presente."""
    valore = request.args.get("invito") or request.args.get("guest_invite") or ""
    if not valore:
        body = request.get_json(silent=True)
        if isinstance(body, dict):
            valore = body.get("invito") or body.get("guest_invite") or ""
    return valore if isinstance(valore, str) else ""


def invito_valido(invito: str) -> bool:
    if not invito or len(invito) > 512:
        return False
    from api.tarot_alpha import _guest_mode
    ok, errore = _guest_mode({"invito": invito})
    return bool(ok and errore is None)


def proprietario_pagina() -> bool:
    """Proprietario per una navigazione GET: cookie firmato + sessione Redis.

    Non richiede X-Agora (è un'intestazione che il browser non manda sulle
    navigazioni). Il cookie è HttpOnly e SameSite=Strict, e una pagina GET non
    modifica nulla, quindi non serve la protezione CSRF delle API.
    """
    if not request.cookies.get(COOKIE):
        return False
    try:
        return browser_owner()
    except Exception:
        return False


def autorizzato_lettura() -> bool:
    """Proprietario o ospite con invito valido: può leggere il canone."""
    body = request.get_json(silent=True)
    if site_owner(body if isinstance(body, dict) else {}):
        return True
    return invito_valido(invito_da_richiesta())


def autorizzato_lettura_pagina() -> bool:
    """Come autorizzato_lettura, per le pagine GET (cookie, non X-Agora)."""
    return proprietario_pagina() or invito_valido(invito_da_richiesta())


def autorizzato_proprietario() -> bool:
    """Solo il proprietario: catalogo completo e pagine private."""
    body = request.get_json(silent=True)
    return site_owner(body if isinstance(body, dict) else {})


def autorizzato_proprietario_pagina() -> bool:
    return proprietario_pagina()


def nega_api():
    return jsonify(errore="Accesso riservato."), 401


def nega_pagina():
    return redirect("/soglia", code=302)
