"""
============================================================
SDQ-1 — motore_autonomo.py
RaffaAutonomo — l'Architetto che DECIDE da solo.
Estende RAFFA-001 con un ciclo autonomo decide→agisci→impara: tiene una
lista di OBIETTIVI, a ogni ciclo sceglie il più promettente tra quelli
azionabili (capacità sicura + un agente vivo che la offre, §5), lo dispaccia
sul bus, registra l'esito e itera. Cerca i risultati e li fa crescere.

Il cancello (limite non negoziabile di CLAUDE.md):
  - Agisce da solo SOLO su capacità nella allowlist `capacita_autonome`.
  - Tutto ciò che è esterno/irreversibile (pubblicare, pagare, deployare,
    inviare, cancellare, condividere…) NON viene eseguito in autonomia:
    diventa una PROPOSTA per Claudio. L'autonomia non scavalca mai il mondo
    fuori senza una mano umana.
  - È limitato (max_cicli), fermabile (`self.attivo = False`), e ogni
    decisione è sul registro di audit.

Non è magia: la "value function" è un'euristica onesta (priorità × novità).
La potenza è che decide, insegue e si ferma dove deve.
Dipendenze: raffa_001.py, bus_onda.py (stesso folder).
© Claudio Terzi
============================================================
"""

from __future__ import annotations

import asyncio
import logging
import uuid
from dataclasses import dataclass, field
from typing import Any

import bus_onda
from bus_onda import Busta, scrivi_audit, CANALE_RISPOSTE, CANALE_EVENTI
from raffa_001 import Raffa

log = logging.getLogger("raffa-autonomo")

#: Capacità che non si eseguono MAI in autonomia (esterne/irreversibili).
#: Qualunque capacità con questi prefissi diventa una proposta per l'umano.
PREFISSI_SENSIBILI = ("pubblica", "deploy", "paga", "invia", "condividi",
                      "cancella", "elimina", "trasferisci", "ordina", "acquista")


@dataclass
class Obiettivo:
    capacita: str
    azione: str
    descrizione: str = ""
    parametri: dict = field(default_factory=dict)
    priorita: float = 1.0
    id: str = field(default_factory=lambda: "OB-" + uuid.uuid4().hex[:6].upper())
    stato: str = "pendente"       # pendente|in_corso|fatto|fallito|proposto
    tentativi: int = 0
    approvato: bool = False       # un umano ha dato il via a questa azione esterna
    risultato: dict | None = None

    def valore(self) -> float:
        """Euristica onesta: priorità attenuata dai tentativi falliti (novità)."""
        return self.priorita * (1.0 / (1 + self.tentativi))


class RaffaAutonomo(Raffa):
    def __init__(self, id_agente: str = "RAFFA-001",
                 capacita_autonome: set[str] | None = None,
                 max_tentativi: int = 2, **kw):
        super().__init__(id_agente, **kw)
        self.obiettivi: list[Obiettivo] = []
        self.capacita_autonome: set[str] = set(capacita_autonome or ())
        self.max_tentativi = max_tentativi
        # gancio opzionale: chiamato (sincrono) quando un obiettivo diventa proposta
        # — es. per avvisare Claudio su Telegram. Non deve mai far cadere il ciclo.
        self.notificatore = None

    # ---------- agenda ----------

    def aggiungi_obiettivo(self, capacita: str, azione: str, *, descrizione: str = "",
                           parametri: dict | None = None, priorita: float = 1.0) -> Obiettivo:
        ob = Obiettivo(capacita=capacita, azione=azione, descrizione=descrizione,
                       parametri=parametri or {}, priorita=priorita)
        self.obiettivi.append(ob)
        return ob

    def proposte(self) -> list[Obiettivo]:
        """Obiettivi che richiedono un sì umano (esterni/irreversibili)."""
        return [o for o in self.obiettivi if o.stato == "proposto"]

    # ---------- il cancello ----------

    def _autonomo(self, capacita: str) -> bool:
        if any(capacita.startswith(p) for p in PREFISSI_SENSIBILI):
            return False
        return capacita in self.capacita_autonome

    def _eseguibile(self, ob: "Obiettivo") -> bool:
        """Azionabile se è autonomo, oppure se un umano l'ha approvato (una volta)."""
        return self._autonomo(ob.capacita) or ob.approvato

    async def approva(self, ob_id: str) -> "Obiettivo | None":
        """Il consenso umano a un'azione esterna/irreversibile. Dopo l'approvazione
        il motore potrà eseguirla; vale per quel singolo obiettivo (CLAUDE.md:
        conferma manuale prima di ogni esecuzione reale)."""
        for ob in self.obiettivi:
            if ob.id == ob_id:
                ob.approvato = True
                if ob.stato == "proposto":
                    ob.stato = "pendente"
                await self._audita("approvata_umano", ob)
                log.info("[%s] obiettivo %s approvato dall'umano.", self.id, ob.id)
                return ob
        return None

    async def applica_approvazioni(self, ids) -> list[str]:
        """Approva in blocco gli obiettivi i cui id sono nell'elenco (es. le
        approvazioni arrivate da Telegram). Ritorna gli id effettivamente applicati."""
        applicati: list[str] = []
        noti = {o.id for o in self.obiettivi}
        for ob_id in ids:
            if ob_id in noti and await self.approva(ob_id) is not None:
                applicati.append(ob_id)
        return applicati

    # ---------- decisione ----------

    async def _candidati(self) -> list[Obiettivo]:
        out: list[Obiettivo] = []
        for ob in self.obiettivi:
            if ob.stato != "pendente" or not self._eseguibile(ob):
                continue
            if await self.agenti_con_capacita(ob.capacita):   # c'è chi sa farlo? (§5)
                out.append(ob)
        return out

    async def _un_ciclo(self) -> Obiettivo | None:
        # i pendenti non-autonomi diventano proposte per Claudio (una volta)
        for ob in self.obiettivi:
            if ob.stato == "pendente" and not self._eseguibile(ob):
                ob.stato = "proposto"
                await self._audita("proposta", ob)
                if self.notificatore is not None:
                    try:
                        self.notificatore(ob)
                    except Exception:  # noqa: BLE001 — una notifica non deve fermare il motore
                        log.exception("[%s] notifica proposta fallita (%s)", self.id, ob.id)

        candidati = await self._candidati()
        if not candidati:
            return None

        ob = max(candidati, key=Obiettivo.valore)     # DECIDE
        ob.stato = "in_corso"
        ob.tentativi += 1
        await self._audita("decide", ob)

        risp = await self.comanda(ob.capacita, ob.azione, ob.parametri)
        if risp is not None and risp.payload.get("ok"):
            ob.stato = "fatto"
            ob.risultato = risp.payload
            await self._audita("fatto", ob)
            self._genera_seguiti(ob, risp)
        elif ob.tentativi >= self.max_tentativi:
            ob.stato = "fallito"
            await self._audita("fallito", ob)
        else:
            ob.stato = "pendente"          # riproverà, con valore attenuato
        return ob

    def _genera_seguiti(self, ob: Obiettivo, risp: Busta) -> None:
        """Gancio dove il motore fa crescere l'agenda dai successi. Di default
        non inventa nulla: la crescita autonoma resta esplicita e sorvegliabile.
        Le sottoclassi possono aggiungere obiettivi qui (quelli esterni nasceranno
        comunque come proposte, grazie al cancello)."""
        return

    async def _audita(self, fase: str, ob: Obiettivo) -> None:
        ev = Busta(mittente=self.id, destinatario="*", tipo="EVENTO",
                   payload={"evento": "decisione_autonoma", "fase": fase,
                            "obiettivo": ob.id, "capacita": ob.capacita,
                            "azione": ob.azione, "stato": ob.stato})
        await scrivi_audit(self.bus.r, ev, nota=f"motore autonomo: {fase}")

    # ---------- i due modi di girare ----------

    async def esegui(self, max_cicli: int = 50, intervallo: float = 0.0,
                     prima_di_ogni_ciclo=None) -> dict[str, Any]:
        """Gira il ciclo decisionale fino a quando non c'è più nulla di azionabile
        o si raggiunge max_cicli. Richiede che i listener (risposte/eventi) siano
        già attivi. `prima_di_ogni_ciclo` (opzionale, sync o async) è chiamato a
        ogni iterazione: è qui che si raccolgono le approvazioni da Telegram."""
        agiti = 0
        for _ in range(max_cicli):
            if not getattr(self, "attivo", True):
                break
            if prima_di_ogni_ciclo is not None:
                esito = prima_di_ogni_ciclo()
                if asyncio.iscoroutine(esito):
                    await esito
            ob = await self._un_ciclo()
            if ob is None:
                break                      # niente da fare: si ferma, non gira a vuoto
            agiti += 1
            if intervallo:
                await asyncio.sleep(intervallo)
        return self.resoconto(agiti)

    def resoconto(self, cicli: int | None = None) -> dict[str, Any]:
        per_stato: dict[str, list[str]] = {}
        for ob in self.obiettivi:
            per_stato.setdefault(ob.stato, []).append(ob.id)
        r = {"fatti": per_stato.get("fatto", []),
             "falliti": per_stato.get("fallito", []),
             "proposte": per_stato.get("proposto", []),
             "pendenti": per_stato.get("pendente", [])}
        if cicli is not None:
            r["cicli"] = cicli
        return r

    async def avvia_autonomo(self, max_cicli: int = 100, intervallo: float = 1.0,
                             prima_di_ogni_ciclo=None) -> dict[str, Any]:
        """Produzione: registra, alza i listener, poi guida da solo."""
        await self._registra()
        await self._scrivi_stato("ATTIVO")
        self.attivo = True
        log.info("[%s] motore autonomo avviato (cap. autonome: %s).",
                 self.id, sorted(self.capacita_autonome))
        listener = asyncio.create_task(asyncio.gather(
            self._loop_heartbeat(),
            self.bus.ascolta([CANALE_RISPOSTE], self._su_risposta),
            self.bus.ascolta([CANALE_EVENTI], self._su_evento),
        ))
        try:
            return await self.esegui(max_cicli=max_cicli, intervallo=intervallo,
                                     prima_di_ogni_ciclo=prima_di_ogni_ciclo)
        finally:
            listener.cancel()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")
    # Esempio: motore autonomo con la sola capacità "skyid" in autonomia.
    motore = RaffaAutonomo(capacita_autonome={"skyid"})
    motore.aggiungi_obiettivo("skyid", "lista", descrizione="censimento identità")
    asyncio.run(motore.avvia_autonomo(max_cicli=10, intervallo=1.0))
