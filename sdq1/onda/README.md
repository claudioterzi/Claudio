# SDQ-1 · ONDA v1.1.1 — il bus nervoso degli agenti

🕒 2026-10-24 · 🟢 Claude (Verde) su modulo di Claudio (`raffa_001.py`)

ONDA è il livello **asincrono e distribuito** di SDQ-1: gli agenti sono
processi indipendenti che dialogano su **Redis pub/sub**, non funzioni in una
pipeline sincrona. È complementare — non sostituisce — l'orchestratore
sincrono in [`sdq1/orchestrator/gerarchico.py`](../orchestrator/gerarchico.py),
pensato per l'esecuzione a grafo in-process di un singolo turno.

## I file

| File | Cos'è |
| :-- | :-- |
| `bus_onda.py` | Le primitive condivise: `Busta`, `BusONDA`, `AgenteONDA`, `scrivi_audit`, le costanti e i nomi di canali/chiavi. **Unica fonte di verità** del protocollo. |
| `raffa_001.py` | **RAFFA-001 · L'Architetto** (modulo di Claudio): l'orchestratore. Unico emittente dei comandi. |
| `test_onda.py` | Test end-to-end con un FakeRedis in-process — nessun Redis richiesto. |

## Le regole del protocollo

- **§1 — Un solo emittente.** Solo l'Architetto pubblica su `sdq1:bus:comandi`.
  Gli altri nodi ascoltano ed eseguono ciò che è instradato a loro.
- **§3 — ACK e reinvio.** L'Architetto attende l'ACK per `TIMEOUT_ACK` (2 s),
  poi **reinvia una volta con lo stesso id**, poi emette `ack_mancato` e
  riassegna il compito a un altro candidato.
- **§5 — Instradamento per capacità.** Nessuna lista cablata: ogni nodo si
  iscrive a un **registro** (`sdq1:bus:registro:<id>`) con le proprie
  `capacita`; l'Architetto sceglie i destinatari leggendo quel registro. Il
  registro ha un TTL e si rinnova a ogni heartbeat: un nodo morto sparisce
  dalla discovery da solo.
- **Rito 1 — SYNC.** All'avvio un agente chiede la sincronizzazione
  all'Architetto, che risponde sul canale privato del nodo.
- **Rito 3 — Epoca.** Solo l'Architetto dichiara una nuova epoca
  (`nuova_epoca`); l'evento invita i nodi a ri-sincronizzarsi.

## Idempotenza (v1.1.1)

Un `COMANDO` con un `id_messaggio` già visto **non viene rieseguito**: il nodo
rimanda l'ACK e, se c'era, la RISPOSTA in cache. Così reinvio §3 e
riassegnazione (stesso id) non producono doppi effetti.

## Ottimizzazioni (2026-11-29)

- **Discovery §5 in blocco:** `BusONDA.leggi_registro()` legge il registro con
  uno SCAN + un solo MGET, invece di una GET per agente (N+1 round-trip) a ogni
  comando. `agenti_con_capacita` ci si appoggia.
- **Una sola pub/sub per nodo:** `ascolta_mappa()` segue più canali su una
  connessione (un esecutore passa da 3 a 1), con un solo loop di ascolto.
- **Riassegnazione §3 funzionante:** il comando porta la propria capacità nel
  payload (`_capacita`), così il reinvio a un altro agente trova i sostituti.

## Avvio

Ogni nodo è un processo. Dalla cartella del bus:

```bash
export SDQ1_REDIS_HOST=127.0.0.1 SDQ1_REDIS_PORTA=6379 SDQ1_REDIS_DB=0
python raffa_001.py        # l'Architetto
# python <altro_agente>.py # gli esecutori (SENTIN, worker, ...)
```

Richiede `redis>=4.2` (`redis.asyncio`). Senza il pacchetto, `bus_onda` resta
importabile ma `BusONDA()` alza un errore chiaro alla costruzione.

## Test

```bash
python test_onda.py        # oppure: pytest test_onda.py
```

Verifica costanti/nomi, serializzazione `Busta`, discovery §5, ACK+RISPOSTA e
l'idempotenza — tutto in-process, senza rete. `test_agente_skyid.py` verifica il
nodo SkyID end-to-end sul bus.

## Nodi del bus

- **SENTIN** (`sentin.py`) — la Sentinella: sorveglia i battiti
  (`sdq1:bus:battito:*`) e pubblica `agente_offline` quando un nodo che aveva
  visto vivo smette di battere. L'Architetto lo ascolta e riassegna i compiti
  orfani (§3). Niente falsi positivi all'avvio; si ri-arma se un nodo torna.
  Avvio: `python sentin.py`.
- **SkyID** (`agente_skyid.py`) — esecutore, capacità `skyid`: identità
  universale via satellite (registra/verifica/lista/revoca/stats). L'Architetto
  instrada qui i comandi `skyid`; l'azione è nel payload. Avvio: `python agente_skyid.py`.
- **Diario** (`agente_diario.py`) — esecutore, capacità `diario`: il racconto di
  sé del sistema (`scrivi`/`leggi`). Prima autonomia *nella realtà* a rischio zero:
  scrive davvero su disco, ma solo nel proprio giornale append-only
  (`output/onda/diario.jsonl`). Avvio: `python agente_diario.py`.

## Motore autonomo

- **RaffaAutonomo** (`motore_autonomo.py`) — l'Architetto che **decide da solo**:
  tiene una lista di obiettivi e, a ogni ciclo, sceglie il più promettente tra
  quelli *azionabili* (capacità sicura + un agente vivo che la offre), lo dispaccia,
  ne registra l'esito e itera (euristica onesta: priorità × novità).
  **Il cancello** (limite non negoziabile): agisce in autonomia solo sulle
  capacità in `capacita_autonome`; tutto ciò che è esterno/irreversibile
  (`pubblica…`, `deploy…`, `paga…`, `invia…`, `cancella…`, …) **non** viene
  eseguito — diventa una **proposta** per Claudio. È limitato (`max_cicli`),
  fermabile (`attivo=False`) e ogni decisione va sul registro di audit.
  Avvio: `python motore_autonomo.py` (o `avvia_autonomo()`).
  **Consenso umano:** una proposta resta tale finché un umano non chiama
  `approva(id_obiettivo)`; solo allora il motore la esegue, per quel singolo
  obiettivo (conferma manuale prima di ogni esecuzione reale). È così che
  l'autonomia arriva *nella realtà* senza mai scavalcare il mondo fuori da sola.
- **Ponte Telegram** (`ponte_telegram.py`) — collega il consenso al bot: quando
  nasce una proposta avvisa Claudio su Telegram (via `bot/pubblica_telegram.py`),
  e legge `bot/inbox.jsonl` (popolato dal ponte, filtrato sulla sola chat di
  Claudio) per applicare le approvazioni. Basta rispondere `approvo OB-XXXXXX`.
  `collega(motore)` imposta la notifica e torna un `prima_di_ogni_ciclo` da dare
  a `esegui`/`avvia_autonomo`. Senza credenziali l'invio degrada in silenzio.

## Da fare (moduli attesi)

- Altri agenti per capacità, ciascuno sottoclasse di `AgenteONDA` con la propria
  `esegui_comando` (sul modello di `agente_skyid.py`).

---
*Primitive del bus costruite da Claude (Verde) a partire da `raffa_001.py` di
Claudio. © Claudio Terzi.*
