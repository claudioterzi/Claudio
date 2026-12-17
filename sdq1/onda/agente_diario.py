"""
============================================================
SDQ-1 — agente_diario.py
Nodo ONDA esecutore: il DIARIO del sistema (capacità "diario").
È la prima autonomia *nella realtà*, a rischio zero: scrive davvero su
disco, ma solo nel proprio giornale locale (append-only, reversibile). È il
"Rosso I" del Seme: dare al sistema un racconto di sé che dura.

Capacità: "diario"
Azioni (payload["azione"]):
  - scrivi · parametri {testo, tag?}   → {voce}            (append sul giornale)
  - leggi  · parametri {quante?=10}    → {voci: [...]}     (ultime N voci)

File: output/onda/diario.jsonl (una voce JSON per riga).
Avvio: `python agente_diario.py`.
Dipendenze: bus_onda.py (stesso folder).
© Claudio Terzi
============================================================
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

from bus_onda import AgenteONDA, Busta  # noqa: E402

log = logging.getLogger("diario")

# repo/output/onda/diario.jsonl — risale da sdq1/onda/ alla radice del repo.
DIARIO_FILE = Path(__file__).resolve().parent.parent.parent / "output" / "onda" / "diario.jsonl"


class DiarioAgente(AgenteONDA):
    RUOLO = "Memoria"
    CASELLE = [3]
    CAPACITA = ["diario"]

    def __init__(self, id_agente: str = "DIARIO-001", percorso: Path | None = None, **kw):
        super().__init__(id_agente, **kw)
        self.percorso = Path(percorso) if percorso else DIARIO_FILE
        self.percorso.parent.mkdir(parents=True, exist_ok=True)

    async def esegui_comando(self, busta: Busta) -> dict:
        azione = busta.payload.get("azione")
        p = busta.payload.get("parametri", {}) or {}

        if azione == "scrivi":
            voce = {
                "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "da": busta.mittente,
                "tag": p.get("tag", ""),
                "testo": p.get("testo", ""),
            }
            with open(self.percorso, "a", encoding="utf-8") as f:
                f.write(json.dumps(voce, ensure_ascii=False) + "\n")
            return {"azione": azione, "voce": voce, "file": str(self.percorso)}

        if azione == "leggi":
            quante = int(p.get("quante", 10))
            voci: list[dict] = []
            if self.percorso.exists():
                righe = self.percorso.read_text(encoding="utf-8").splitlines()
                for r in righe[-quante:]:
                    try:
                        voci.append(json.loads(r))
                    except ValueError:
                        continue
            return {"azione": azione, "voci": voci}

        raise ValueError(f"azione diario sconosciuta: {azione!r}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")
    asyncio.run(DiarioAgente().avvia())
