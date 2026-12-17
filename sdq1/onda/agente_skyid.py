"""
============================================================
SDQ-1 — agente_skyid.py
Nodo ONDA che espone SkyID (identità universale via satellite) come
CAPACITÀ del bus. L'Architetto (RAFFA-001) instrada qui ogni comando con
capacità "skyid" (§5); le azioni sono scelte dal payload.

Capacità: "skyid"
Azioni (payload["azione"]):
  - registra  · parametri: {foto, nome?}        → {identita}
  - verifica  · parametri: {foto, skyid}        → {verificata, skyid}
  - lista     · parametri: {}                   → {identita: [...]}
  - revoca    · parametri: {skyid}              → {revocata}
  - stats     · parametri: {}                   → {stats}

Avvio (un processo per nodo), dalla cartella del bus:
    python agente_skyid.py

Dipendenze: bus_onda.py (stesso folder), sdq1/skyid.py (modulo padre).
© Claudio Terzi
============================================================
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))                     # bus_onda (import piatto)
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))    # skyid (sdq1/)

from bus_onda import AgenteONDA, Busta  # noqa: E402
from skyid import SkyIDSystem           # noqa: E402

log = logging.getLogger("skyid-agente")


class SkyIDAgente(AgenteONDA):
    RUOLO = "Anagrafe"
    CASELLE = [7]
    CAPACITA = ["skyid"]

    def __init__(self, id_agente: str = "SKYID-NODE-001", **kw):
        super().__init__(id_agente, **kw)
        self.sistema = SkyIDSystem()

    async def esegui_comando(self, busta: Busta) -> dict:
        azione = busta.payload.get("azione")
        p = busta.payload.get("parametri", {}) or {}

        if azione == "registra":
            ident = self.sistema.registra(p.get("foto", ""), p.get("nome", ""))
            return {"azione": azione, "identita": ident.to_dict()}
        if azione == "verifica":
            ok = self.sistema.verifica(p.get("foto", ""), p.get("skyid", ""))
            return {"azione": azione, "skyid": p.get("skyid", ""), "verificata": ok}
        if azione == "lista":
            return {"azione": azione,
                    "identita": [i.to_dict() for i in self.sistema.lista()]}
        if azione == "revoca":
            return {"azione": azione, "revocata": self.sistema.revoca(p.get("skyid", ""))}
        if azione == "stats":
            return {"azione": azione, "stats": self.sistema.statistiche()}

        raise ValueError(f"azione SkyID sconosciuta: {azione!r}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")
    asyncio.run(SkyIDAgente().avvia())
