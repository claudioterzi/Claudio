# R³∞ — verifica del CANON_INDEX v3 unificato

10 dicembre 2026 — Claudio Terzi. Candidato, non promozione canonica.

Il riferimento di lavoro rimane `docs/CANON_INDEX.json` sul ramo `candidate/muse-canon-index-v3-20261210`: 35 riferimenti, 32 candidate, tre approvazioni in principio locali e 14 conflitti aperti. Il presente intervento aggiunge strumenti di verifica senza alterare l'indice unificato. Le tre eccezioni locali non autorizzano una promozione definitiva.

- `python scripts/verify_canon_index.py`: controllo strutturale in sola lettura.
- `python scripts/verify_canon_index.py --online`: ricalcolo dei Git blob SHA-1 dai file pubblici a commit fissati; nessuna credenziale.
- `python -m unittest discover -s tests -p test_canon_index.py -v`: controlli positivi e mutazioni del candidato unificato.

La cartella `history/raffaello-v3-candidate.1/` conserva i quattro file originali del candidato Raffaello da 34 fonti. Le diciture storiche sullo stato locale restano inalterate: descrivono il momento della creazione, non l'attuale presenza su un ramo pubblico. L'archivio non sostituisce l'indice unificato. Nessuna attestazione di accesso live Letta, nessuna esportazione di memoria privata e nessun nuovo agente. Revisione indipendente ancora richiesta.
