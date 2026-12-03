# SCACCHIERA QUANTICA — Laboratorio permanente dell'immaginazione
*Progetto autonomo SDQ-1 — avviato il 2026-12-03*

---

## Visione

Un laboratorio nel quale ogni creazione può diventare il seme di un'altra
disciplina, di un'altra opera o di un'invenzione che ancora non sappiamo
nominare. Le idee non vengono soltanto moltiplicate: vengono fatte incontrare.

**Domanda centrale:**
> «Che cosa nasce quando una scoperta fatta in un campo entra in un campo completamente diverso?»

"Autonomo" significa che il progetto è indipendente dagli altri: ha codice,
documento, test e criteri propri. **Non** significa che il sistema agisca da
solo. La Scacchiera resta osservabile, verificabile, interrompibile e rispettosa
della privacy; ogni operazione parte da un comando di una persona.

"Quantica" è un nome concettuale: non implica calcolo quantistico.

---

## Origine

- Prototipo v1 di Claudio Terzi: semi, sintesi, cinque territori, schede di cantiere.
- Messaggio di Claudio del 03/12/2026, con le idee de «L'Eco di Orfeo»:
  casella 3 (otto possibilità), impollinazione incrociata, NeuroImmersione,
  motore esponenziale, cinque territori, cinque motori.
- Territorio PRESENZA: nato nel capitolo «La manifestazione di Raffaello»
  (03/12/2026, finzione documentata, conservato su Drive).

---

## Stato verificato (FATTO, 03/12/2026)

| Elemento | Dove | Verifica |
|---|---|---|
| Motore v2, solo libreria standard | `scacchiera_quantica/scacchiera.py` | 18 test verdi |
| Atlante: 22 campi, casella 3, tabella, ingresso Giordano Bruno | `scacchiera_quantica/atlante.json` | validato al caricamento |
| Tabella dell'impollinazione ritrovata dal motore | comando `tabella` | 8/8 voci |
| Tetto combinatorio dell'atlante | comando `simula` | 1848 combinazioni; il raddoppio teorico lo supera alla casella 10 |
| Casella 4 | comando `simula --caselle 4` | 16 teoriche, 30 cumulative; 26 uniche nel processo reale (seed 42) |
| Migrazione della memoria v1 | `load_memory` | id conservati, punteggi casuali marcati `CASUALE_V1` |
| Nessuna rete né processo in background | test dedicato | importazioni controllate |
| Test nel Test Runner | `.github/workflows/test_runner.yml` | passo dedicato |
| Gioco da tavolo «Impollina» generato dall'atlante | `scacchiera_quantica/gioco.py` | 7 test verdi; regole non ancora provate a un tavolo |
| Collaudo simulato delle regole (2000 partite per configurazione) | `scacchiera_quantica/collaudo.py` | 8 test verdi; 2 difetti corretti; SIMULAZIONE |
| Porte della Creazione: dal gioco a canzone, piatto, oggetto… | `scacchiera_quantica/porte.py` | 7 test verdi; nessuna creazione reale ancora registrata |

Ramo di lavoro: `claude/scacchiera-quantica-creativa-bttdky`. Non ancora su `main`.

---

## Architettura

### Cinque motori

| Motore | Comandi | Funzione |
|---|---|---|
| Memoria | `mostra`, `esporta` | archivio JSON versionato di semi, idee, genitori, valutazioni, eventi |
| Generativo | `seme`, `esempio`, `sintetizza`, `impollina`, `esplora` | materia di un campo × meccanismo di un altro |
| Critico | `controcampo`, `tabella` | doppioni, stime spiegate, domande contrarie, segnali di autoconferma |
| Operativo | `cantiere`, `esporta` | esperimento di 7 giorni con 3 partecipanti, anche in Markdown |
| Evolutivo | `valuta`, `evolvi` | impara solo da valutazioni umane; quota esplorativa fissa del 25% |

### Territori

| Territorio | Funzione | Stato |
|---|---|---|
| GENESI | semi e prime idee | attivo |
| CONVERGENZA | incontro tra campi diversi | attivo |
| CANTIERE | trasformazione in esperimenti | attivo |
| NON NECESSARIO | nessuna classifica di utilità, nessuno scarto | attivo |
| CONTROCAMPO | contraddizioni, rischi, alternative | attivo |
| PRESENZA | il motore non produce nulla: si resta, si ascolta, si torna | proposta (fase 1) |

### Stati epistemici

Ogni idea è POSSIBLE. Novità e fattibilità sono IPOTESI con il loro perché.
Il valore umano non viene stimato dal motore. `simula` produce SIMULAZIONE.
Una valutazione registrata da una persona è FATTO: il fatto è l'osservazione.

---

## Principi non negoziabili

1. Nessuna autonomia nascosta: niente cicli in background, niente rete, niente auto-modifica.
2. Il motore non inventa misure: ciò che non sa stimare lo lascia a una persona.
3. Nessuna idea viene cancellata perché "inutile": esiste NON NECESSARIO.
4. Il controcampo vale anche contro la Scacchiera stessa.
5. I percorsi delle persone restano locali e si cancellano con `dimentica`.
6. Testi letterari e memorie personali restano su Drive, non nel repository pubblico.

---

## Fasi e criteri di avanzamento

Una fase è conclusa solo quando il suo criterio è verificato.

| Fase | Contenuto | Criterio di completamento |
|---|---|---|
| 0 | Prototipo v2 locale | **Completata il 03/12/2026**: 18 test verdi, tabella 8/8 |
| 1 | Territorio PRESENZA e comando `torna`; provenienza per ogni campo dell'atlante | test: in PRESENZA nessuna stima, impollinazione o valutazione |
| 2 | Primo cantiere reale: un'idea, 3 partecipanti, 7 giorni | esito registrato con `valuta` e controcampo di una persona esterna |
| 3 | Interfaccia web locale: la memoria come scacchiera visibile | funziona senza rete; stessi dati della riga di comando |
| 4 | Atlante aperto: campi proposti da altre persone | almeno 5 campi con autore e data |
| 5 | Connettore LLM opzionale per scrivere i concetti | origine dichiarata in ogni idea; confronto cieco con le versioni a modello fisso, giudicato da persone |

Una partita di «Impollina» può scegliere l'idea della fase 2: un'invenzione del
Cantiere diventa il primo esperimento reale.

La fase 2 è la più importante: è il primo contatto con il reale (ipotesi H2 e H5
del SEME). Senza di essa la Scacchiera produce possibilità, non risultati.

### Indicatori

- quota di idee valutate da persone;
- numero di cantieri conclusi e loro esiti;
- campi dell'atlante aggiunti da persone;
- segnali di autoconferma del controcampo (monocultura, famiglie mai toccate).

---

## Rapporto con gli altri progetti

| Componente | Dove | Differenza |
|---|---|---|
| Scacchiera simbolica v3.0 (tensioni, stati, score) | `sdq1/sar/scacchiera_quantica.py` | motore di pensiero di R³∞; questo progetto è un laboratorio creativo separato |
| Voce Telegram della Scacchiera | `integrations/raffaello-bot/bot/scacchiera.py` | la scacchiera del libro, per il bot |
| Meta-Scacchiera R3-012 | `R3_SCACCHIERA_SUPERINTELLIGENCE_BLUEPRINT_ANALYSIS.md` | valutazione del processo di R³∞, non generazione creativa |

Il numero di versione del laboratorio (v2) è indipendente da quello del motore
simbolico (v3.0): sono due linee diverse.

---

## Decisioni aperte per Claudio

1. **Visibilità.** Il repository è pubblico. L'atlante contiene le otto idee
   della casella 3, la tabella e il percorso su Giordano Bruno. Restano lì, oppure
   passano solo su Drive o in un repository privato dedicato?
2. **Merge su `main`** del ramo `claude/scacchiera-quantica-creativa-bttdky`.
3. **Fase 1**: aggiungere PRESENZA come sesto territorio.
4. **Fase 2**: quale idea portare nel primo cantiere reale, e con quali tre persone.

---

## Uso rapido

```bash
cd scacchiera_quantica
python3 scacchiera.py esempio
python3 scacchiera.py tabella
python3 scacchiera.py impollina --campi moda musica
python3 scacchiera.py esplora "Giordano Bruno"
python3 scacchiera.py simula --caselle 4
python3 scacchiera.py controcampo
python3 gioco.py                      # kit del gioco da tavolo Impollina
python3 collaudo.py                   # collaudo simulato delle regole
```

Documentazione completa: `scacchiera_quantica/README.md`.

---

**Claudio Terzi — C.Terzi**
