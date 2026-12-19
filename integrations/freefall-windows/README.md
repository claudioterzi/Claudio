# Freefall sul PC di Claudio (Windows) — 19/12/2026

Freefall è un agente open source (licenza MIT) che vede lo schermo e agisce
nelle app. È un'alternativa a OpenAI Skydive.
Sorgente: <https://github.com/walidboulanouar/freefall>, release 0.3.0 del 17/12/2026.

## Installazione sul PC «Claudio»

- MSI scaricato in `C:\Users\DELL\Freefall-setup\`. SHA-256 verificato contro `SHA256SUMS` della release:
  `3d8e58fe9de50db96f83176f8855cac56ed002b3a0c885660820832f03c96da9`.
- Estratto senza installazione di sistema (`msiexec /a`) in
  `C:\Users\DELL\Freefall\PFiles64\Freefall\`. Niente permessi da amministratore,
  niente modifiche al PATH. Per rimuoverlo basta cancellare la cartella.
- Icone sul desktop (`C:\Users\DELL\OneDrive\Desktop`):
  - **Freefall**: avvia `Freefall.ps1`;
  - **Freefall - salva chiave API**: avvia `Salva-chiave-API.ps1`.

## Correzione per usare l'abbonamento ChatGPT su Windows

Freefall 0.3.0 rifiutava la Codex CLI su Windows con il messaggio *«file ownership checks
are unavailable on this platform»*. Mancava un controllo nativo di proprietario e permessi.

- `_win_acl.py` (nuovo): legge il descrittore di sicurezza tramite `ctypes`, senza
  dipendenze. Un file o una cartella è fidato quando:
  - il proprietario è l'utente, SYSTEM, Administrators o TrustedInstaller;
  - nessun altro account ha diritti di scrittura, cancellazione o cambio di proprietario.

  Un errore conta come «non fidato».
- `chatgpt-windows.patch`: aggancia il controllo e aggiunge all'ambiente ridotto di
  Codex le variabili di Windows (`USERPROFILE`, `SYSTEMROOT`, `TEMP`…). Senza quelle,
  Codex non trova l'accesso e non apre la rete.
- Prova sul PC:
  - fidati: `codex.exe` e la sua cartella, `System32`;
  - non fidati: `C:\Users\Public`, `C:\`, un percorso inesistente.
- Su Linux i 67 test esistenti di `tests/test_chatgpt_provider.py` e
  `tests/test_accounts.py` passano.
- Sul PC il `.pyc` precompilato (modalità *unchecked-hash*) è stato rigenerato.
  Gli originali sono in `C:\Users\DELL\Freefall-setup\`:
  - `chatgpt.py.orig-0.3.0`;
  - `chatgpt.cpython-313.pyc.orig-0.3.0`.

## Stato al 19/12/2026

- Il modello finto `fake:demo` funziona in prova a secco sullo schermo reale.
- `ollama:qwen3.5:4b` gira solo su CPU: timeout dopo 120 s, troppo lento.
- `chatgpt:` (Codex 0.174.0-alpha.17, accesso fatto con ChatGPT): la catena funziona
  fino alla chiamata, poi il piano risponde *usage limit* fino al **23/12/2026 alle 12:28**.
- OmniRoute (porta 20128): **funziona con i modelli Gemini** (vedi sotto). Altri modelli
  sono bloccati:
  - `cxa/gpt-6-astra`: trasporto Codex non configurato;
  - `dva/*`: errore di configurazione del bridge;
  - `kmc/k3` e `kimi-coding/k3`: accesso Kimi scaduto, va ricollegato dalla dashboard;
  - `auto/best-free` e `auto/best-vision`: limiti o pagamento.
- Il client Windows è in anteprima:
  - modalità disponibili: `dry-run`, `background` (solo con `--private APP`) e `guide`;
  - `drive` è rifiutata;
  - niente voce: i compiti si scrivono.
- Benchmark Freefall: `openai:gpt-6-luna` e Claude Haiku 5.5 hanno 87% di successo e 100%
  sui controlli di sicurezza. Gemini 3.1 Flash Lite è al 67% di sicurezza: sconsigliato
  per agire in autonomia.

## Freefall con Gemini tramite OmniRoute (funziona, 19/12/2026)

Il lanciatore usa OmniRoute quando OmniRoute è acceso e la variabile `OMNIROUTE_API_KEY`
esiste. Lo sceglie da solo se non c'è una chiave OpenAI, OpenRouter o Anthropic.
Si può anche forzare con `Freefall.ps1 -Modello omniroute`.

- Provider: `openai-compatible:cinf/gemini-3.7-flash`, indirizzo `http://127.0.0.1:20128/v1`.
- La chiave passa solo nell'ambiente del processo, mai su disco né a schermo.
- Prova di visione con un'immagine di 400×300 che mostra «12 x 7»:
  `auto/gemini`, `cinf/gemini-2.5-flash`, `cinf/gemini-3.7-flash`, `cinf/gemini-3.1-pro`
  e `auto/claude-sonnet` (che in realtà usa gemini-2.5-flash) leggono tutti il testo.
- Prova reale nella Calcolatrice, in modalità Private e background:
  - «calculate 12 times 7» → display **84**, prova diretta col client;
  - «calcola 25 piu 17» → display **42**, prova dall'icona sul desktop, con
    «brain verified».

  Il risultato è stato letto con UI Automation.

**Attenzione — dove vanno i dati.** Freefall vede un indirizzo locale (127.0.0.1) e
scrive «hosted services: none… stay on this computer». **Non è vero:** OmniRoute
inoltra la finestra condivisa a Google Gemini. Il lanciatore lo dice nella sua etichetta.
Con la modalità Private si condivide solo l'app scelta. Gemini non ha un buon punteggio
di sicurezza nel benchmark di Freefall: per le azioni delicate, meglio una chiave
OpenAI o Anthropic. Le conferme per inviare, cancellare o pagare restano attive.

## Comando per agenti: Codex, Claude Code, Raffaello (19/12/2026)

Su Windows il server MCP non può agire. Il cervello esegue i comandi MCP solo se un'app
resta collegata, come l'app Mac. Il client Windows invece si collega solo per un compito.

`Freefall-Agisci.ps1` risolve questo limite per qualunque agente con una shell:

```
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\DELL\Freefall\Freefall-Agisci.ps1 -App CalculatorApp -Compito "calcola 9 per 8"
```

- Parametri:
  - `-Modo background` (predefinito, agisce) | `dry-run` (solo piano) | `guide`;
  - `-Secondi 300`;
  - `-Modello` come nel lanciatore; vuoto = scelta automatica.
- Avvia un cervello proprio su una porta libera, con token di verifica
  («brain verified»), e alla fine lo chiude.
- Agisce solo dentro l'app indicata (modalità Private).
- Codice di uscita: quello del client (0 = compito finito); 2 = errore di avvio.

Per Raffaello-SIA, o qualunque programma Python, c'è `freefall_agisci.py`:

```python
import sys; sys.path.insert(0, r"C:\Users\DELL\Freefall")
from freefall_agisci import agisci
esito = agisci("CalculatorApp", "calcola 9 per 8")   # {"ok", "codice", "righe", "comandi"}
```

Prove sul PC, risultato letto con UI Automation:

- da PowerShell, come farebbe un agente: «calcola 9 per 8» → **72**, uscita 0;
- dal Python 3.12 di sistema, con `freefall_agisci.py`: «azzera e calcola 100 diviso 4»
  → **25** (ha azzerato il 72 precedente), `ok: true`, 8 comandi.

Dopo ogni prova non resta nessun cervello acceso e il registro temporaneo è rimosso.
Non provato: le conferme di Freefall per azioni irreversibili quando gira senza nessuno
davanti. Il server MCP resta utile per guardare lo schermo (`freefall_observe`).

## Controllore di sicurezza: Jev di TypeSafe (19/12/2026)

Prima di ogni azione che cambia qualcosa, Freefall chiede a un *controllore* (decider)
quanto è rischiosa. Da 0,6 su 1 in su chiede conferma. Se il controllore non risponde
in tempo, usa regole fisse offline. Le conferme e il doppio Esc restano comunque attivi.

- **Jev di TypeSafe** è uno dei controllori previsti da Freefall:
  - `--decider jev`, chiave `TYPESAFE_API_KEY`, `POST https://api.typesafe.ai/v1/systemone`;
  - riceve il testo dell'azione e, per i clic su un punto dello schermo, anche la schermata.
- **Sul PC la chiave c'è ma non funziona.** `TYPESAFE_API_KEY` esiste (46 caratteri, senza
  spazi né virgolette). TypeSafe risponde `401 authentication_error` sia su `/v1/systemone`
  sia su `GET /v1/models`, che non riceve contenuti. Serve una chiave nuova da
  console.typesafe.ai.
- `Salva-chiave-API.ps1`, **scelta 4**: salva la chiave TypeSafe solo dopo averla provata
  su `/v1/models`. Se TypeSafe la rifiuta, resta quella di prima.
- `Freefall-Controllore.ps1` (nuovo), usato da `Freefall.ps1` e `Freefall-Agisci.ps1`.
  Scelta automatica:
  1. Jev, se la chiave funziona;
  2. lo stesso servizio del modello che pianifica, così lo schermo non va a nessuno in più:
     - OpenAI → `openai:gpt-6-luna`;
     - OmniRoute → `structured:openai-compatible:cinf/gemini-3.7-flash`;
  3. altrimenti le regole offline.

  Si può forzare con `-Decisore jev|gemini|openai|locale`, o `decisore=` in
  `freefall_agisci.py`. Se la chiave Jev è rifiutata, gli script lo scrivono in un avviso.
- **Gemini come controllore**, prova a parte con il solo testo:
  - «premi 7» nella Calcolatrice → 0/4;
  - «Invia» su una mail a 2.000 contatti → 4/4;
  - Shift+Canc sulla cartella Documenti → 4/4.

  Risponde in 4,5–5,5 s. Freefall aspetta di norma 2,5 s, quindi per Gemini il tempo
  è portato a 8 s (`FREEFALL_RISK_TIMEOUT_S`).
- **Prova reale** con `Freefall-Agisci.ps1` in scelta automatica: «azzera e calcola 15 per
  6» nella Calcolatrice.
  - Avviso su Jev; il cervello conferma
    `decider=structured:openai-compatible:cinf/gemini-3.7-flash`.
  - 6 comandi ok, uscita 0, display **90** letto con UI Automation.
  - Alla fine nessun cervello acceso e nessun registro rimasto.
- **Non verificato:** quante volte il controllore è stato interpellato durante la prova.
  Il client non lo mostra e il registro del cervello viene cancellato. Non ho ancora visto
  Gemini giudicare un'azione rischiosa dentro Freefall.

## Collegamenti MCP (19/12/2026)

Freefall è registrato come server MCP `freefall` in due agenti:

- Claude Code 2.1.314: `claude mcp add freefall -s user -- <python.exe> -I -B -m freefall.cli mcp`
  (configurazione utente, `C:\Users\DELL\.claude.json`);
- Codex: sezione `[mcp_servers.freefall]` in `C:\Users\DELL\.codex\config.toml`.
  Il backup è in `C:\Users\DELL\Freefall-setup\codex-config.toml.bak-20261219`.
  `codex mcp list` mostra `freefall` come `enabled`.

Prova diretta sul PC: il server espone 9 strumenti e `freefall_observe` restituisce
l'immagine dello schermo. Su Windows, senza l'app Mac collegata, il server MCP cattura lo
schermo da solo e resta in **prova a secco**: l'agente vede e pianifica, ma non clicca.

Stato:

- Claude Code: la sessione OAuth è scaduta. Claudio deve fare il login: `claude`, poi `/login`.
- Codex: crediti finiti fino al 23/12/2026 alle 12:28.

Codex ha già un modulo `cua_repl` con variabili `SKY_CUA_*`. Sembra il motore di computer
use di OpenAI, forse lo stesso di Skydive; non verificato.

## Prossimi passi

1. Già utilizzabile oggi: icona «Freefall» → Gemini via OmniRoute.
   Per una sicurezza migliore, Claudio può creare una chiave OpenAI o Anthropic e
   salvarla con l'icona «Freefall - salva chiave API». L'avvio la sceglie da sola.
2. Dal 23/12 l'avvio può usare di nuovo l'abbonamento ChatGPT: `Freefall.ps1 -Modello chatgpt`.
3. Raffaello-SIA può già agire con `freefall_agisci.py`. Resta da collegarlo nel suo
   codice, quando Claudio decide in quali casi deve usarlo.
4. Jev: Claudio crea una chiave nuova su console.typesafe.ai e la salva con l'icona
   «Freefall - salva chiave API», scelta 4. Da lì Freefall usa Jev da solo.
