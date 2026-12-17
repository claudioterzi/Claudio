"""
============================================================
SDQ-1 — sentin.py
SENTIN — la Sentinella del bus ONDA.
Sorveglia i battiti (`sdq1:bus:battito:*`) e, quando un nodo che aveva
visto vivo smette di battere (chiave scaduta o timestamp troppo vecchio),
pubblica su CANALE_EVENTI l'evento `agente_offline`. L'Architetto
(RAFFA-001) lo ascolta già e riassegna i compiti orfani del caduto (§3).

Non annuncia nodi mai visti vivi (nessun falso positivo all'avvio) e
ri-arma l'allarme se un nodo torna a battere.

Avvio (un processo): dalla cartella del bus, `python sentin.py`.
Dipendenze: bus_onda.py (stesso folder).
© Claudio Terzi
============================================================
"""

from __future__ import annotations

import asyncio
import logging
import time

import bus_onda
from bus_onda import (
    AgenteONDA, Busta, scrivi_audit,
    CANALE_EVENTI, INTERVALLO_HEARTBEAT, chiave_heartbeat,
)

log = logging.getLogger("sentin")

#: Prefisso delle chiavi di battito, senza id (per lo scan e lo strip).
_PREFISSO_BATTITO = chiave_heartbeat("")


class Sentin(AgenteONDA):
    RUOLO = "Sentinella"
    CASELLE = [9]
    CAPACITA = ["sorveglio"]

    def __init__(self, id_agente: str = "SENTIN-001",
                 soglia_offline: float | None = None,
                 intervallo: float | None = None, **kw):
        super().__init__(id_agente, **kw)
        # un nodo è "caduto" se non batte da più di soglia_offline secondi
        # (oltre il margine di qualche heartbeat mancato).
        self.soglia_offline = soglia_offline or (2.5 * INTERVALLO_HEARTBEAT)
        self.intervallo = intervallo or INTERVALLO_HEARTBEAT
        self._conosciuti: set[str] = set()   # nodi visti vivi almeno una volta
        self._offline: set[str] = set()      # già annunciati offline (evita doppioni)

    # ---------- avvio ----------

    async def avvia(self) -> None:
        await self._registra()
        await self._scrivi_stato("ATTIVO")
        self.attivo = True
        log.info("[%s] Sentinella in veglia (soglia %.0fs).", self.id, self.soglia_offline)
        await asyncio.gather(self._loop_heartbeat(), self._loop_sorveglianza())

    async def _loop_sorveglianza(self) -> None:
        while self.attivo:
            try:
                await self._scansiona()
            except Exception:  # noqa: BLE001 — la veglia non deve mai morire
                log.exception("[%s] errore nella scansione", self.id)
            await asyncio.sleep(self.intervallo)

    # ---------- lettura dei battiti ----------

    async def _leggi_battiti(self) -> dict[str, float]:
        battiti: dict[str, float] = {}
        async for chiave in self.bus.r.scan_iter(match=f"{_PREFISSO_BATTITO}*", count=200):
            val = await self.bus.r.get(chiave)
            if val is None:
                continue
            idn = chiave[len(_PREFISSO_BATTITO):]
            try:
                battiti[idn] = float(val)
            except (TypeError, ValueError):
                continue
        return battiti

    # ---------- la scansione (una passata) ----------

    async def _scansiona(self) -> list[str]:
        """Una passata di sorveglianza. Ritorna gli id annunciati offline ora."""
        ora = time.time()
        battiti = await self._leggi_battiti()
        vivi = {idn for idn, ts in battiti.items()
                if ora - ts <= self.soglia_offline and idn != self.id}

        # nodi tornati a battere: li ri-armo e li conosco
        self._offline -= vivi
        self._conosciuti |= vivi

        nuovi_offline: list[str] = []
        for idn in self._conosciuti:
            if idn == self.id or idn in vivi or idn in self._offline:
                continue
            await self._annuncia_offline(idn)
            self._offline.add(idn)
            nuovi_offline.append(idn)
        return nuovi_offline

    async def _annuncia_offline(self, idn: str) -> None:
        ev = Busta(mittente=self.id, destinatario="*", tipo="EVENTO",
                   payload={"evento": "agente_offline", "dettagli": {"id": idn}})
        log.warning("[%s] agente offline: %s — annuncio sul bus", self.id, idn)
        await self.bus.pubblica(CANALE_EVENTI, ev)
        await scrivi_audit(self.bus.r, ev, nota="agente offline rilevato")

    async def esegui_comando(self, busta: Busta):
        raise ValueError("SENTIN sorveglia, non esegue")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")
    asyncio.run(Sentin().avvia())
