# Scacchiera Quantica v2 — laboratorio creativo locale

Un laboratorio dell'immaginazione locale, trasparente e interrompibile. La v1
moltiplicava le idee; la v2 le fa **incontrare**: una scoperta nata in un campo
diventa un'invenzione in un campo diverso.

Python 3.10+ e nessuna dipendenza esterna.

## Avvio rapido

```bash
cd scacchiera_quantica
python3 scacchiera.py esempio                      # i due semi e la casella 3 (8 idee curate)
python3 scacchiera.py tabella                      # il motore ritrova la tabella dell'impollinazione
python3 scacchiera.py impollina --campi moda musica
python3 scacchiera.py impollina 52e7 3440          # due idee (id o prefisso): museo × sinfonia
python3 scacchiera.py esplora "Giordano Bruno"     # NeuroImmersione
python3 scacchiera.py esplora "Giordano Bruno" --altrove
python3 scacchiera.py simula --caselle 4           # motore esponenziale: teoria contro realtà
python3 scacchiera.py controcampo                  # segnali di autoconferma nella memoria
python3 scacchiera.py mostra
```

Ogni comando accetta `--json` per un'uscita leggibile da altri programmi e
`--memoria PERCORSO` (o la variabile `SCACCHIERA_MEMORY`) per usare un altro file.
I comandi della v1 (`seed`, `synthesize`, `workshop`, `list`) funzionano ancora.

## Come funziona l'impollinazione

L'atlante (`atlante.json`) descrive ogni campo con:

- **materie**: le cose che il campo produce (abiti, quadri, romanzi…), con una
  soglia di accesso da 1 a 3;
- **meccanismi**: ciò che il campo ha scoperto e che può migrare altrove
  («che generano composizioni sonore attraverso il movimento»), con una
  complessità da 1 a 3;
- **famiglia**, **parole chiave** e una **lente** (la domanda che il campo porta
  su qualunque tema).

Un'invenzione è una **materia di un campo con il meccanismo di un altro**:
abiti (moda) + composizioni sonore dal movimento (musica). Il comando `tabella`
verifica che il motore ritrovi tutte le otto voci della tabella curata e mostra
le altre sette combinazioni che ogni coppia offre.

## I cinque motori

| Motore | Comandi | Cosa fa |
|---|---|---|
| Memoria | `mostra`, `esporta` | archivio JSON versionato: semi, idee, genitori, valutazioni, eventi |
| Generativo | `seme`, `esempio`, `sintetizza`, `impollina`, `esplora` | combina materie e meccanismi |
| Critico | `controcampo`, `tabella` | doppioni, stime spiegate, domande contrarie, autoconferma |
| Operativo | `cantiere`, `esporta` | scheda di esperimento di 7 giorni, anche in Markdown |
| Evolutivo | `valuta`, `evolvi` | impara solo da valutazioni umane, con quota esplorativa del 25% |

## I cinque territori

- **GENESI** — semi e prime idee;
- **CONVERGENZA** — idee nate dall'incontro di due campi;
- **CANTIERE** — idee che hanno una scheda di esperimento;
- **NON NECESSARIO** — `libera ID`: l'idea esce da ogni classifica di utilità e
  non viene mai scartata;
- **CONTROCAMPO** — `controcampo ID` aggiunge domande contrarie;
  `controcampo` da solo cerca nella memoria i segnali di autoconferma
  (monocultura, famiglie mai toccate, nessuna verifica umana, nessuna idea
  libera, punteggi casuali ereditati, scelte che inseguono solo i successi).

## Stati epistemici

| Dato | Stato | Significato |
|---|---|---|
| ogni idea | POSSIBLE | una possibilità, non un risultato |
| novità e fattibilità | IPOTESI | stime euristiche, ognuna con il proprio perché |
| valore umano | — | il motore non lo stima: lo registra una persona con `valuta` |
| `simula` | SIMULAZIONE | conteggi teorici e simulati, nessuna idea elaborata |
| valutazione | FATTO | il fatto è l'osservazione registrata, non la qualità assoluta |

La memoria v1 viene migrata alla prima apertura: gli id restano gli stessi e i
vecchi punteggi, estratti a caso, vengono marcati `CASUALE_V1`.

## Motore esponenziale

`simula` confronta il raddoppio teorico (casella 4: 16 candidate, 30 in totale)
con un processo reale nel quale ogni idea nuova genera due figlie e i doppioni
non generano. Mostra anche il **tetto dell'atlante**, cioè quante combinazioni
distinte esistono davvero. Il conteggio teorico supera il tetto alla casella 10:
oltre quel punto la crescita esponenziale produce soltanto ripetizioni. Per
crescere davvero servono nuovi semi e nuovi campi, cioè contributi umani.

## NeuroImmersione

`esplora INGRESSO` propone quattro direzioni e una nuova creazione. Per Giordano
Bruno il percorso è curato; per gli altri ingressi le direzioni vengono dalle
lenti dei campi e dichiarano che i contenuti vanno cercati su fonti verificate.
La persona può:

- `--approfondisci CAMPO` — nasce una nuova possibilità dal percorso;
- `--rifiuta` — la scacchiera non insiste e non ripropone quei suggerimenti;
- `--altrove` — un campo della famiglia meno visitata, fuori dalle direzioni proposte.

## Sicurezza, privacy e realtà

- Nessuna rete, nessun processo in background, nessuna auto-modifica: un test
  verifica che il modulo non importi librerie di rete o di processo.
- Ogni operazione parte da un comando esplicito, viene registrata e si
  interrompe chiudendo il processo.
- `memory.json` resta locale: il `.gitignore` del repository esclude i file
  JSON. I percorsi di esplorazione si cancellano con `dimentica`.
- Il motore è deterministico: con lo stesso `--seed` produce le stesse idee e
  gli stessi id.
- "Quantica" è un nome concettuale: non implica calcolo quantistico.

## Gioco da tavolo: Impollina

`gioco.py` trasforma l'atlante in un gioco da tavolo cooperativo per 3–6
persone (30–45 minuti): 44 carte Materia, 44 carte Meccanismo, 12 carte
Controcampo e un tabellone con i sei territori, PRESENZA compresa.

```bash
python3 gioco.py                 # scrive gioco_impollina.html: regole, tabellone, carte da stampare
```

Ogni turno è un'impollinazione giocata a voce: una materia di un campo, il
meccanismo di un altro, 30 secondi per raccontarla, una domanda contraria, e il
tavolo sceglie il territorio. La regola del cantiere (al massimo 4 pallini)
coincide con la fattibilità stimata dal motore (≥ 0.5). Si vince insieme solo se
il tabellone resta vario: tante invenzioni nel Cantiere quanti giocatori,
almeno una nel Non necessario, tutte e sei le famiglie. Un'invenzione del
Cantiere può diventare il primo esperimento reale della fase 2.

Il file HTML è generato e non viene versionato; aggiungendo un campo
all'atlante il gioco riceve nuove carte.

Per rifare il gioco con una grafica migliore, `brief_grafico.py` scrive
`BRIEF_GRAFICO_IMPOLLINA_CYBERPUNK.md`: un brief per un'altra IA o per un
grafico con la direzione visiva cyberpunk (palette, font, misure di carte e
tabellone, prompt per le immagini) e tutte le 100 carte con un codice.
`--json PERCORSO` scrive gli stessi dati in JSON. Un test controlla che il brief
nel repository corrisponde all'atlante.

### Collaudo simulato

`collaudo.py` gioca migliaia di partite con giocatori modello, per trovare i
difetti meccanici delle regole. È una SIMULAZIONE: non misura il divertimento e
non sostituisce una partita vera.

```bash
python3 collaudo.py --partite 2000
```

Il primo collaudo (3 dicembre 2026) ha trovato due difetti, ora corretti:
- il mazzo Controcampo ha 12 carte e la regola «quando un mazzo finisce» chiudeva
  la partita dopo 12 turni: con 6 giocatori si perdeva sempre. Ora il Controcampo
  si rimescola;
- Presenza toglieva invenzioni dai territori prima della verifica della vittoria.
  Ora si controlla prima la vittoria.

Con le regole corrette un tavolo che collabora vince quasi sempre (99–100%): il
gioco non ha ancora tensione. Il collaudo prova anche due proposte: «Luci della
città» (sbilanciata: 0% di vittorie con 6 giocatori, 95% con 4) e «La notte di
Neo-Agorà» (12 domande come orologio, sei banchi nel Cantiere; tra 3 e 6 giocatori
la percentuale di vittorie cambia di poco). Sono IPOTESI: decide Claudio, dopo una
partita vera.

## Porte della Creazione: dal gioco al mondo reale

Un'invenzione di Impollina può uscire dal tavolo e diventare una cosa vera.
`porte.py` prende due carte del gioco e prepara il kit della porta giusta:

```bash
python3 porte.py MAT-18 MEC-01                 # Ricette + composizioni sonore: porta Cucina e porta Canzone
python3 porte.py MAT-04 MEC-01 --porta canzone # stile e messaggio per il testo, pronti per Suno
python3 porte.py --elenco
```

Le porte sono sette:
- **Canzone:** Suno.
- **Cucina:** si apre il frigo e si cucina davvero.
- **Immagine.**
- **Racconto.**
- **Prototipo:** con Claude.
- **Oggetto:** fatto a mano.
- **Incontro:** con persone vere.

Ogni campo ha una porta naturale. Ogni kit contiene i passi, i testi da incollare, la sicurezza e le regole oneste: dichiarare
l'uso dell'IA, niente voci o volti altrui senza consenso, niente dati personali.
Ogni kit finisce riportando la creazione nella Scacchiera come nuovo seme.
`porte.py` non si collega a nessun servizio: prepara il testo, e la persona lo usa.

## Test

```bash
python -m unittest tests.test_scacchiera_quantica tests.test_gioco_impollina tests.test_porte_creazione tests.test_collaudo_impollina -v
```

## Evoluzioni possibili

1. interfaccia web locale per esplorare la memoria come una scacchiera;
2. connettore LLM opzionale, con modello scelto esplicitamente, per scrivere i
   concetti: mai come autorità autonoma, sempre con l'origine dichiarata;
3. atlante modificabile da più persone, con provenienza di ogni campo;
4. registro di consenso per i partecipanti dei cantieri.
