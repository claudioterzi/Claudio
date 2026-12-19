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
- OmniRoute (porta 20128): i modelli provati rispondono 402 o 400
  (`auto/gpt`, `cxa/gpt-6-astra`, `dva/*`, `auto/best-vision`).
- Il client Windows è in anteprima:
  - modalità disponibili: `dry-run`, `background` (solo con `--private APP`) e `guide`;
  - `drive` è rifiutata;
  - niente voce: i compiti si scrivono.
- Benchmark Freefall: `openai:gpt-6-luna` e Claude Haiku 5.5 hanno 87% di successo e 100%
  sui controlli di sicurezza. Gemini 3.1 Flash Lite è al 67% di sicurezza: sconsigliato
  per agire in autonomia.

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

1. Claudio crea una chiave OpenAI o Anthropic e la salva con l'icona
   «Freefall - salva chiave API». L'avvio la sceglie da solo.
2. Dal 23/12 l'avvio può usare di nuovo l'abbonamento ChatGPT: `Freefall.ps1 -Modello chatgpt`.
3. Collegare Raffaello-SIA a Freefall tramite `freefall mcp`. Il server MCP passa dallo
   stesso controllo di sicurezza; HTTP solo su 127.0.0.1, con token.
