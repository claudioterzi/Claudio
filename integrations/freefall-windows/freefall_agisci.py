"""Ponte Python verso Freefall per Raffaello-SIA e altri agenti sul PC di Claudio.

Claude, 19/12/2026. Usa Freefall-Agisci.ps1: un compito, dentro una sola app
(modalità Private), con un cervello Freefall verificato che si chiude alla fine.

    import sys; sys.path.insert(0, r"C:\\Users\\DELL\\Freefall")
    from freefall_agisci import agisci
    esito = agisci("CalculatorApp", "calcola 9 per 8")
    print(esito["ok"], esito["righe"])

I limiti restano quelli di Freefall: il tasto Esc premuto due volte ferma tutto,
e le azioni irreversibili (inviare, cancellare, pagare, inserire password)
chiedono conferma. Il modulo non li aggira.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

SCRIPT = Path(r"C:\Users\DELL\Freefall\Freefall-Agisci.ps1")
MODI = ("background", "dry-run", "guide")


def agisci(app: str, compito: str, modo: str = "background", secondi: int = 300, modello: str = "",
           decisore: str = "") -> dict:
    """Esegue `compito` dentro `app` e restituisce {ok, codice, righe, comandi}.

    `modo`: background (agisce), dry-run (solo piano), guide.
    `modello`: vuoto per la scelta automatica, oppure
    openai, openrouter, anthropic, omniroute, chatgpt o locale.
    `decisore`: controllore di sicurezza; vuoto = automatico (Jev se la chiave
    TypeSafe funziona), oppure jev, gemini, openai o locale.
    """
    if not app.strip() or not compito.strip():
        raise ValueError("servono un'app e un compito")
    if modo not in MODI:
        raise ValueError(f"modo deve essere uno di {MODI}")
    args = [
        "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT),
        "-App", app, "-Compito", compito, "-Modo", modo, "-Secondi", str(int(secondi)),
    ]
    if modello:
        args += ["-Modello", modello]
    if decisore:
        args += ["-Decisore", decisore]
    proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=int(secondi) + 90)
    righe = [r for r in (proc.stdout + proc.stderr).splitlines() if r.strip()]
    comandi = [r for r in righe if r.startswith("c_")]
    ok = proc.returncode == 0 and all(" ok=true" in r for r in comandi)
    return {"ok": ok, "codice": proc.returncode, "righe": righe, "comandi": len(comandi)}


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 3:
        sys.exit("uso: python freefall_agisci.py APP \"COMPITO\" [background|dry-run|guide]")
    print(json.dumps(agisci(sys.argv[1], sys.argv[2], *(sys.argv[3:4])), ensure_ascii=False, indent=2))
