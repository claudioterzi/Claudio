# Impollina — Edizione Neon · Brief grafico

Questo documento contiene tutto ciò che serve per realizzare la versione grafica
definitiva del gioco da tavolo cooperativo **Impollina**, con uno stile
cyberpunk. Regole, numeri e testi delle carte sono definitivi; la grafica è da
realizzare. I dati delle carte vengono dall'atlante della Scacchiera Quantica
(22 campi). Lo stesso contenuto esiste in JSON (`brief_grafico.py --json`).

## 0. Istruzioni per l'IA che riceve questo brief

Sei direttrice o direttore artistico e impaginatore di un gioco da tavolo.

1. Non cambiare regole, numeri o testi. Se trovi un errore, segnalalo a parte senza correggerlo.
2. I testi stampati sono in italiano, esattamente come scritti qui.
3. Disegna un'arte originale: nessun personaggio, marchio, logo, franchise o stile
   riconoscibile di un artista. Niente armi, sangue o sessualizzazione: il gioco è per chi ha almeno 10 anni.
4. Le immagini generate non contengono lettere. Titoli, testi delle carte e regole si
   impaginano dopo, con i font indicati.
5. Il colore non è mai l'unico segnale: ogni famiglia ha un'icona, ogni territorio un
   simbolo, i pallini hanno anche il numero. In bianco e nero tutto deve restare riconoscibile.
6. Se non puoi fare tutto, segui quest'ordine:
   1. una tavola di stile con sei carte Materia (una per famiglia), una Meccanismo, una Controcampo e i tre dorsi;
   2. il tabellone;
   3. il mazzo completo;
   4. il regolamento;
   5. la scatola.
7. Consegna PDF stampabili o file vettoriali. In alternativa, HTML e CSS che usino i dati del paragrafo 9.

## 1. Il gioco in breve

- **Nome:** Impollina — Edizione Neon.
- **Sottotitolo:** «Nella città che non dorme, le idee si incrociano.»
- Cooperativo, da 3 a 6 giocatori, 30–45 minuti, dai 10 anni.
- **Componenti:** 100 carte (44 Materia, 44 Meccanismo, 12 Controcampo), un tabellone con sei territori e un regolamento.
- **Meccanica:** una Materia (ciò che un campo produce) e un Meccanismo (ciò che un
  altro campo ha scoperto) formano un'invenzione, letta ad alta voce. Il tavolo la colloca in un territorio.
- **Ideazione:** Claudio Terzi. Il gioco nasce dalla Scacchiera Quantica, un laboratorio dell'immaginazione.

## 2. Direzione visiva: cyberpunk luminoso

**Atmosfera.** Una città di notte, dopo la pioggia: neon riflessi sull'asfalto
bagnato, insegne olografiche, cavi, mercati notturni, giardini sui tetti. È un
cyberpunk abitato e cooperativo: la tecnologia è nelle mani delle persone, e le strade
sono piene di gente che costruisce insieme. Niente distopia cupa, niente violenza.

**Parole chiave:** neon, pioggia, riflessi, ologrammi, circuiti, vetro, cromo, scanline, glitch leggero.

**Regola della leggibilità.** Bagliori, glitch e texture stanno su cornici, fondi e
illustrazioni. Il testo sta sempre su un pannello pieno, senza effetti dietro.

| Sì | No |
|---|---|
| bagliore sottile nel colore della famiglia | bagliore dietro il testo |
| glitch solo nel distretto Controcampo e sulle carte domanda | glitch ovunque |
| contrasto alto, testo chiaro su pannello scuro | testo neon sottile su fondo scuro |
| persone in piccolo, di spalle o in silhouette, mentre collaborano | volti in primo piano, armi, soldati |
| PRESENZA calda e senza neon | PRESENZA con lo stesso stile degli altri distretti |

### Palette di base

| Ruolo | Nome | Hex |
|---|---|---|
| Fondo | Notte | `#07070D` |
| Pannelli e testo delle carte | Asfalto | `#13131F` |
| Linee e cornici | Cromo | `#3A3A52` |
| Testo principale | Luce | `#F4F4FA` |
| Testo secondario | Nebbia | `#A7A9BE` |

**Bagliore:** lo stesso colore dell'elemento, al 40% di opacità. Su schermo il raggio è
di 6–12 px; in stampa è un alone di 1–2 mm.

### Famiglie

Le carte hanno il colore della famiglia del loro campo.

| Famiglia | Colore | Hex | Icona | Motivo nella finestra illustrata | Campi |
|---|---|---|---|---|---|
| arti | Magenta | `#FF2A6D` | prisma che scompone un raggio | onde sonore e pennellate di luce | musica, teatro, pittura, arte |
| quotidiano | Ambra | `#FFC400` | tazza fumante | insegne di bottega, vapore, trame di tessuto | moda, architettura, cucina, gioco, comunità |
| pensiero | Viola | `#A64DFF` | occhio con iride a spirale | pagine sospese, biblioteche olografiche | filosofia, letteratura, educazione, storia |
| tecnologie | Verde neon | `#39FF88` | chip con otto piedini | tracce di circuito, griglie, piccoli droni | realtà virtuale, intelligenza artificiale, simulazione, robotica |
| concetti | Olografico | `#F2F0FF` | tre nodi collegati | costellazioni di punti e linee iridescenti | memoria, possibilità |
| scienze | Ciano | `#00E5FF` | molecola esagonale | lenti, orbite, strumenti di misura | astronomia, ecologia, scienza dei dati |

### Glifi dei campi

Servono 22 glifi a linea singola, uno per campo, da mettere nella finestra
illustrata insieme al motivo della famiglia. Il glifo usa lo stesso spessore di tratto dell'icona di famiglia.

| Campo | Famiglia | Glifo |
|---|---|---|
| musica | arti | forma d'onda |
| moda | quotidiano | ago e filo |
| filosofia | pensiero | due profili che si guardano |
| realtà virtuale | tecnologie | visore |
| teatro | arti | sipario aperto |
| intelligenza artificiale | tecnologie | fumetto con scintilla |
| pittura | arti | pennello |
| architettura | quotidiano | arco |
| cucina | quotidiano | cucchiaio di legno |
| memoria | concetti | fotografia istantanea |
| letteratura | pensiero | libro aperto |
| simulazione | tecnologie | cubo in fil di ferro |
| educazione | pensiero | lavagna |
| gioco | quotidiano | dado |
| arte | arti | cornice vuota |
| possibilità | concetti | sentiero che si biforca |
| storia | pensiero | clessidra |
| astronomia | scienze | pianeta con anello |
| ecologia | scienze | foglia |
| comunità | quotidiano | cerchio di mani |
| scienza dei dati | scienze | istogramma |
| robotica | tecnologie | braccio meccanico |

### Tipografia

| Uso | Font (Google Fonts, licenza OFL) | Pesi |
|---|---|---|
| Titoli, nomi dei territori, logo | Chakra Petch | 600 e 700 |
| Etichette: campo, codice, pallini | JetBrains Mono | 500 e 700 |
| Testo delle carte e del regolamento | Atkinson Hyperlegible | 400 e 700 |

**Corpi del testo:**
- testo delle carte: 10–11 pt;
- etichetta del campo: 7 pt, maiuscolo;
- regolamento: 10,5 pt, interlinea 1,4;
- nomi dei territori sul tabellone: 28–36 pt.

## 3. Tabellone: la mappa di Neo-Agorà

**Formato:** A2 orizzontale (594 × 420 mm), piegato in quattro.

**Fascia superiore** (40 mm): il logo IMPOLLINA in Chakra Petch e la legenda delle sei
famiglie, con colore, icona e nome.

**Distretti.** Sotto la fascia c'è una vista dall'alto di una città notturna, divisa in
sei distretti su una griglia 3 × 2. Ogni distretto ha:
- il nome del territorio;
- il nome del distretto;
- il simbolo;
- la frase;
- un'area per le coppie di carte, di almeno 140 × 95 mm, segnata da un riquadro luminoso tratteggiato.

| Posizione | Territorio (da stampare) | Distretto | Colore | Simbolo | Frase da stampare |
|---|---|---|---|---|---|
| in alto a sinistra | GENESI | La Fonderia | `#FFD23F` | scintilla | Qui stanno i mazzi: ogni invenzione nasce da qui. |
| in alto al centro | CONVERGENZA | L'Incrocio | `#2BD97C` | due frecce che si incrociano | Belle, ancora da pensare. Si possono riaprire con un Incontro. |
| in alto a destra | CANTIERE | Il Cantiere | `#FF8A1F` | chiave inglese | Si possono provare davvero in 7 giorni. |
| in basso a sinistra | NON NECESSARIO | Il Giardino Inutile | `#FF7AC8` | farfalla | Inutili e bellissime. Non vanno giustificate. |
| in basso al centro | CONTROCAMPO | Lo Specchio | `#FF3355` | punto interrogativo spezzato | Domande aperte: nessuno ha saputo rispondere. |
| in basso a destra | PRESENZA | La Stanza Quieta | `#F2E3C6` | cerchio vuoto | A fine partita: qui non si vince e non si perde. |

**Contrasti voluti tra i distretti:**
- **Controcampo** è l'unico distretto con colori invertiti e glitch.
- **Presenza** è l'unico senza neon: luce calda di lampada su fondo `#1A1612`. Si usa
  solo a fine partita e non dà punti.

**Genesi** ospita i tre mazzi coperti: disegnare tre sagome di carta come segnaposto.

## 4. Carte

### Formato

- Formato poker: 63 × 88 mm.
- Angoli arrotondati: raggio 3 mm.
- Abbondanza: 3 mm per lato, quindi file di 69 × 94 mm (815 × 1110 px a 300 dpi).
- Margine di sicurezza: 4 mm.

### Carta Materia e carta Meccanismo

Le misure partono dal bordo superiore della carta finita.

| Zona | Altezza | Contenuto |
|---|---|---|
| Intestazione | 0–11 mm | banda nel colore della famiglia, con testo `#07070D`. A sinistra il campo (JetBrains Mono 7 pt, maiuscolo). A destra «MATERIA» o «MECCANISMO» e il codice della carta |
| Finestra | 11–41 mm | motivo della famiglia e glifo del campo, con cornice neon di 0,5 mm |
| Testo | 41–78 mm | pannello pieno `#13131F` con il testo stampato in Atkinson Hyperlegible 700, 10–11 pt, colore `#F4F4FA` |
| Piede | 78–88 mm | a sinistra icona e nome della famiglia; a destra tre segmenti LED (accesi quanti sono i pallini) e il numero, per esempio «2/3» |

**Materia e Meccanismo a confronto:**
- **Materia:** la finestra mostra un oggetto e la cornice è continua.
- **Meccanismo:** la finestra mostra un processo (frecce, tracce di circuito) e la cornice è tratteggiata come una pista di circuito.
- **Testo del Meccanismo:** inizia con «…», perché si legge dopo la Materia: «Tessuti» + «…che generano composizioni sonore attraverso il movimento».

**Pallini:**
- **Materia:** quanto è difficile procurarsi o realizzare la materia.
- **Meccanismo:** quanto è complesso il meccanismo.

### Carta Controcampo

- Non ha finestra illustrata.
- Cornice rossa `#FF3355` con interruzioni glitch.
- Nella parte alta, un grande «?» spezzato occupa il 40% dell'altezza.
- La domanda è in Atkinson Hyperlegible 400, 11–12 pt, su pannello pieno.

### Dorsi

| Mazzo | Dorso |
|---|---|
| Materia | griglia esagonale ciano `#00E5FF` su Notte; al centro un esagono con la parola MATERIA |
| Meccanismo | tracce di circuito magenta `#FF2A6D` su Notte; al centro un ingranaggio con la parola MECCANISMO |
| Controcampo | fasce di rumore glitch rosso `#FF3355`; al centro un grande «?» e la parola CONTROCAMPO |

## 5. Regolamento (testo da impaginare)

**Formato:** A4, fronte e retro.
- Fronte: Preparazione e Il turno.
- Retro: Incontro, Regola del cantiere, Vittoria, Fine della partita, Dopo la partita.

**Versioni:**
- fondo Notte con testo Luce;
- versione chiara (fondo bianco, testo `#13131F`) per le stampanti di casa.

### Preparazione

Mescolate tre mazzi separati (Materia, Meccanismo, Controcampo) e metteteli su Genesi.
Ognuno pesca 3 Materie e 3 Meccanismi. Inizia chi ha inventato qualcosa più di recente.

### Il turno

1. **Componi.** Gioca una Materia e un Meccanismo di campi diversi e leggi l'invenzione ad alta voce: «Tessuti» + «…che generano composizioni sonore attraverso il movimento».
2. **Racconta.** In 30 secondi: che cos'è, per chi è, dove la useresti.
3. **Controcampo.** Chi siede alla tua sinistra pesca una carta Controcampo e te la legge. Hai un minuto per rispondere.
4. **Il tavolo sceglie.** Al tre gli altri indicano insieme un territorio: Cantiere, Convergenza o Non necessario. Decide la maggioranza; in parità decidi tu. Prima del voto, chi ha letto la domanda dice se ha avuto una risposta: se no, l'invenzione va in Controcampo e non si vota.
5. **Pesca** fino a tornare a 3 Materie e 3 Meccanismi.

### Incontro

Invece di comporre, puoi riaprire un'invenzione in Convergenza: prendine una carta e
uniscila a una carta della tua mano di tipo opposto e di campo diverso. La carta rimasta
sola torna in fondo al suo mazzo. Poi prosegui da «Racconta».

### Regola del cantiere

Un'invenzione votata per il Cantiere ci entra solo se i pallini delle due carte sommano al massimo 4.
Con più pallini il tavolo deve descriverne, in una frase, una versione semplice e senza
tecnologia; se non ci riesce, l'invenzione va in Convergenza.

### Si vince insieme se, alla fine

- nel Cantiere ci sono tante invenzioni quanti giocatori;
- nel Non necessario ce n'è almeno una;
- sul tabellone compaiono tutte e sei le famiglie di colore.

Altrimenti la Scacchiera ha confermato sé stessa: rimescolate e rigiocate.

### Fine della partita

Dopo 4 giri completi, o prima se finisce il mazzo Materia o Meccanismo. Il mazzo
Controcampo non chiude la partita: quando finisce, rimescolate le domande già lette.
Prima si controlla la vittoria. Poi ognuno sceglie un'invenzione da qualunque territorio,
la posa in Presenza e dice perché ci tornerebbe. Non vale niente, ed è il momento più importante.

### Dopo la partita

Le invenzioni del Cantiere possono diventare un esperimento vero: sceglietene una e
provatela per 7 giorni con 3 persone.

## 6. Esempio di partita per il regolamento e per la foto della scatola

Una partita a tre giocatori, a metà. Sul tabellone:

- CANTIERE: «Tessuti» (moda) + «…che generano composizioni sonore attraverso il movimento» (musica)
- CANTIERE: «Ricette» (cucina) + «…che evocano epoche e ricordi» (memoria)
- CONVERGENZA: «Universi» (realtà virtuale) + «…che obbediscono alle diverse concezioni filosofiche» (filosofia)
- NON NECESSARIO: «Macchine lente» (robotica) + «…che si reggono sul dono e non sullo scambio» (comunità)
- CONTROCAMPO: «Osservatori civici» (scienza dei dati) + «…che conservano anche ciò che è stato scartato» (memoria)
- CONTROCAMPO: la carta domanda «Quali dati raccoglie, e servono davvero?»

Ci sono due invenzioni nel Cantiere (ne serve una per giocatore) e una nel Non necessario.
Tutte e sei le famiglie sono già sul tabellone.

## 7. Prompt per i generatori di immagini

I prompt sono in inglese perché i generatori rendono meglio. Le immagini non devono
contenere testo. Ogni prompt termina con: `original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`.

### Tabellone completo, formato 3:2

`Top-down illustrated map of a rain-soaked night city divided into six districts in a 3 by 2 grid: a vertical foundry dropping glowing seed capsules (amber), an elevated crossroads where light trails braid together (green), a friendly construction site with scaffolding and small drones (orange), a rooftop garden with holographic butterflies (pink), a wall of cracked mirrors with red glitch reflections (red), a quiet warm room with a lamp and two chairs and no neon (warm cream). Each district leaves an empty dark rectangle for cards. Neon reflections on wet asphalt, cables, small people working together, flat even lighting, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`

### Un distretto alla volta (qualità migliore, da comporre)

- **GENESI — La Fonderia**: `Illustrated district of a rainy night city seen from above at a slight angle: a tall vertical foundry dropping glowing seed-like capsules of light into baskets, amber #FFD23F neon, wet reflective ground, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **CONVERGENZA — L'Incrocio**: `Elevated city crossroads at night where ribbons of light in many colours braid together into one knot, green #2BD97C neon dominant, rain, reflections, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **CANTIERE — Il Cantiere**: `Friendly night construction site: scaffolding, open workbenches, small delivery drones carrying parts, a few people building together, orange #FF8A1F work lights, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **NON NECESSARIO — Il Giardino Inutile**: `Rooftop garden above a neon city: glowing flowers, holographic butterflies, an empty swing, pink #FF7AC8 light, playful and useless on purpose, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **CONTROCAMPO — Lo Specchio**: `Wall of cracked mirrors in a narrow alley, reflections inverted and slightly glitched, red #FF3355 neon, chromatic aberration, mysterious but not threatening, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **PRESENZA — La Stanza Quieta**: `Quiet small room sheltered from the rain: one warm lamp, two empty chairs facing each other, blurred distant neon through a wet window, no neon inside, warm cream #F2E3C6 light, calm, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`

### Motivi delle famiglie (finestre illustrate)

- **arti** (`#FF2A6D`): `seamless dark pattern for a card illustration window, flowing sound waves and brushstrokes made of light, neon #FF2A6D glow on near-black #13131F, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **quotidiano** (`#FFC400`): `seamless dark pattern for a card illustration window, shop sign silhouettes, rising steam, woven fabric texture, neon #FFC400 glow on near-black #13131F, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **pensiero** (`#A64DFF`): `seamless dark pattern for a card illustration window, floating pages and spiral library shelves, neon #A64DFF glow on near-black #13131F, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **tecnologie** (`#39FF88`): `seamless dark pattern for a card illustration window, circuit traces, grids and tiny drones, neon #39FF88 glow on near-black #13131F, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **concetti** (`#F2F0FF`): `seamless dark pattern for a card illustration window, constellations of dots linked by thin iridescent lines, neon #F2F0FF glow on near-black #13131F, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- **scienze** (`#00E5FF`): `seamless dark pattern for a card illustration window, lenses, orbits and measuring instruments drawn as thin lines, neon #00E5FF glow on near-black #13131F, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`

### Dorsi

- `Card back, hexagonal grid of thin cyan #00E5FF neon lines on near-black #07070D, a larger empty hexagon in the centre, symmetrical, 63:88, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- `Card back, magenta #FF2A6D circuit traces converging on an empty gear shape in the centre, near-black #07070D, symmetrical, 63:88, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`
- `Card back, horizontal red #FF3355 glitch noise bands on near-black, a large broken question-mark shape in the centre, 63:88, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`

### Copertina della scatola

`Two hands from different people placing two glowing cards side by side on a wet neon-lit table, the cards' light merging into a new shape that floats above them, rainy night city blurred behind, square format, original artwork, no text, no letters, no logos, no recognizable characters or brands, no weapons, hopeful cyberpunk, clean composition for print`

## 8. Note di stampa

- I neon escono dalla gamma CMYK: in stampa appaiono più spenti. Per un effetto vivo
  servono inchiostri fluorescenti come quinto colore, altrimenti va accettata la resa.
- Per le grandi campiture scure si usa il nero ricco: C60 M40 Y40 K100.
- Il testo sotto 12 pt si stampa solo in nero (K) o bianco, mai in quadricromia.
- Una prova di stampa in bianco e nero deve permettere di riconoscere famiglie e territori dalle icone.

## 9. Dati delle carte

I testi vanno stampati esattamente così. Il codice compare in piccolo nell'intestazione.

### Materia · 44 carte

| Codice | Campo | Famiglia | Testo stampato | Pallini |
|---|---|---|---|---|
| MAT-01 | musica | arti | Composizioni | 1 |
| MAT-02 | musica | arti | Sinfonie | 2 |
| MAT-03 | moda | quotidiano | Abiti | 2 |
| MAT-04 | moda | quotidiano | Tessuti | 1 |
| MAT-05 | filosofia | pensiero | Dialoghi | 1 |
| MAT-06 | filosofia | pensiero | Domande aperte | 1 |
| MAT-07 | realtà virtuale | tecnologie | Universi | 3 |
| MAT-08 | realtà virtuale | tecnologie | Ambienti immersivi | 3 |
| MAT-09 | teatro | arti | Personaggi | 1 |
| MAT-10 | teatro | arti | Spettacoli | 2 |
| MAT-11 | intelligenza artificiale | tecnologie | Assistenti generativi | 2 |
| MAT-12 | intelligenza artificiale | tecnologie | Agenti conversazionali | 2 |
| MAT-13 | pittura | arti | Quadri | 1 |
| MAT-14 | pittura | arti | Affreschi | 2 |
| MAT-15 | architettura | quotidiano | Stanze | 2 |
| MAT-16 | architettura | quotidiano | Piazze | 2 |
| MAT-17 | cucina | quotidiano | Esperienze gastronomiche | 1 |
| MAT-18 | cucina | quotidiano | Ricette | 1 |
| MAT-19 | memoria | concetti | Archivi personali | 1 |
| MAT-20 | memoria | concetti | Ricordi condivisi | 1 |
| MAT-21 | letteratura | pensiero | Romanzi | 1 |
| MAT-22 | letteratura | pensiero | Racconti | 1 |
| MAT-23 | simulazione | tecnologie | Scenari simulati | 3 |
| MAT-24 | simulazione | tecnologie | Modelli sperimentali | 2 |
| MAT-25 | educazione | pensiero | Corsi | 1 |
| MAT-26 | educazione | pensiero | Lezioni | 1 |
| MAT-27 | gioco | quotidiano | Civiltà virtuali | 3 |
| MAT-28 | gioco | quotidiano | Giochi da tavolo | 1 |
| MAT-29 | arte | arti | Musei | 2 |
| MAT-30 | arte | arti | Opere partecipative | 2 |
| MAT-31 | possibilità | concetti | Mappe delle alternative | 1 |
| MAT-32 | possibilità | concetti | Versioni parallele | 2 |
| MAT-33 | storia | pensiero | Cronache | 1 |
| MAT-34 | storia | pensiero | Mappe storiche | 1 |
| MAT-35 | astronomia | scienze | Planetari | 2 |
| MAT-36 | astronomia | scienze | Mappe del cielo | 1 |
| MAT-37 | ecologia | scienze | Giardini | 1 |
| MAT-38 | ecologia | scienze | Ecosistemi urbani | 2 |
| MAT-39 | comunità | quotidiano | Assemblee di quartiere | 1 |
| MAT-40 | comunità | quotidiano | Feste civiche | 1 |
| MAT-41 | scienza dei dati | scienze | Visualizzazioni di dati | 2 |
| MAT-42 | scienza dei dati | scienze | Osservatori civici | 2 |
| MAT-43 | robotica | tecnologie | Robot sociali | 3 |
| MAT-44 | robotica | tecnologie | Macchine lente | 2 |

### Meccanismo · 44 carte

| Codice | Campo | Famiglia | Testo stampato | Pallini |
|---|---|---|---|---|
| MEC-01 | musica | arti | …che generano composizioni sonore attraverso il movimento | 2 |
| MEC-02 | musica | arti | …che costruiscono il senso con le pause e le note escluse | 1 |
| MEC-03 | moda | quotidiano | …che si adattano al corpo e all'umore di chi partecipa | 2 |
| MEC-04 | moda | quotidiano | …che rendono visibile un'identità senza bisogno di parole | 1 |
| MEC-05 | filosofia | pensiero | …che obbediscono alle diverse concezioni filosofiche | 2 |
| MEC-06 | filosofia | pensiero | …che mettono alla prova le proprie premesse | 1 |
| MEC-07 | realtà virtuale | tecnologie | …che si espandono in nuove regioni a ogni esplorazione | 3 |
| MEC-08 | realtà virtuale | tecnologie | …che si attraversano con il corpo e non solo con lo sguardo | 3 |
| MEC-09 | teatro | arti | …che cambiano a ogni replica secondo il pubblico | 2 |
| MEC-10 | teatro | arti | …che trasformano gli spettatori in coautori | 2 |
| MEC-11 | intelligenza artificiale | tecnologie | …che improvvisano entro un universo narrativo coerente | 2 |
| MEC-12 | intelligenza artificiale | tecnologie | …che creano variazioni senza uno scopo assegnato | 2 |
| MEC-13 | pittura | arti | …che mostrano più punti di vista nello stesso istante | 1 |
| MEC-14 | pittura | arti | …che rivelano gli strati nascosti sotto la superficie | 2 |
| MEC-15 | architettura | quotidiano | …in cui è possibile entrare e abitare | 2 |
| MEC-16 | architettura | quotidiano | …che cambiano destinazione nel corso della giornata | 2 |
| MEC-17 | cucina | quotidiano | …che trasformano ingredienti poveri in una festa | 1 |
| MEC-18 | cucina | quotidiano | …che si tramandano modificandosi a ogni passaggio di mano | 1 |
| MEC-19 | memoria | concetti | …che evocano epoche e ricordi | 1 |
| MEC-20 | memoria | concetti | …che conservano anche ciò che è stato scartato | 1 |
| MEC-21 | letteratura | pensiero | …che si leggono in ordini diversi producendo storie diverse | 1 |
| MEC-22 | letteratura | pensiero | …che danno voce a chi di solito resta fuori campo | 1 |
| MEC-23 | simulazione | tecnologie | …che si esplorano dall'interno | 3 |
| MEC-24 | simulazione | tecnologie | …che mostrano le conseguenze di una scelta prima di compierla | 3 |
| MEC-25 | educazione | pensiero | …in cui sperimentare decisioni sociali | 2 |
| MEC-26 | educazione | pensiero | …che si imparano spiegando a qualcun altro | 1 |
| MEC-27 | gioco | quotidiano | …che premiano la collaborazione invece della vittoria | 1 |
| MEC-28 | gioco | quotidiano | …con regole che i partecipanti possono riscrivere | 1 |
| MEC-29 | arte | arti | …che accolgono il contributo di chi arriva dopo | 1 |
| MEC-30 | arte | arti | …che espongono anche le versioni abbandonate | 1 |
| MEC-31 | possibilità | concetti | …che cambiano attraverso le scelte dei visitatori | 2 |
| MEC-32 | possibilità | concetti | …che mostrano le strade non prese senza presentarle come previsioni | 2 |
| MEC-33 | storia | pensiero | …che seguono una stessa idea attraverso i secoli | 1 |
| MEC-34 | storia | pensiero | …che raccontano il prezzo pagato per la libertà di pensiero | 1 |
| MEC-35 | astronomia | scienze | …che cambiano scala dal granello di sabbia alle galassie | 2 |
| MEC-36 | astronomia | scienze | …che rendono percepibile ciò che è troppo lontano per i sensi | 2 |
| MEC-37 | ecologia | scienze | …che si rigenerano usando i propri scarti | 2 |
| MEC-38 | ecologia | scienze | …che crescono solo se tutte le parti collaborano | 1 |
| MEC-39 | comunità | quotidiano | …che decidono insieme che cosa conservare | 1 |
| MEC-40 | comunità | quotidiano | …che si reggono sul dono e non sullo scambio | 1 |
| MEC-41 | scienza dei dati | scienze | …che rendono visibili le assenze nei dati | 2 |
| MEC-42 | scienza dei dati | scienze | …che misurano senza sorvegliare | 2 |
| MEC-43 | robotica | tecnologie | …che imparano dai propri errori davanti a tutti | 3 |
| MEC-44 | robotica | tecnologie | …che chiedono aiuto invece di fingere di sapere | 2 |

### Controcampo · 12 carte

| Codice | Domanda |
|---|---|
| DOM-01 | Chi resta escluso da questa invenzione? |
| DOM-02 | Esiste già una versione semplice, senza tecnologia? |
| DOM-03 | Il secondo campo aggiunge qualcosa o fa solo da decorazione? |
| DOM-04 | Che cosa succede se il meccanismo non funziona? |
| DOM-05 | Quale influenza esercita sulle scelte delle persone? Come la rendi visibile? |
| DOM-06 | Chi la pagherebbe, e chi ci guadagnerebbe? |
| DOM-07 | Che cosa ti farebbe cambiare idea? |
| DOM-08 | Che cosa si rompe se la usano mille persone? |
| DOM-09 | Che cosa ne penserebbe una persona scettica? |
| DOM-10 | Quali dati raccoglie, e servono davvero? |
| DOM-11 | Che cosa resta se togli lo schermo? |
| DOM-12 | Come la spiegheresti a un bambino di dieci anni? |

## 10. Criteri di accettazione

- [ ] 100 carte: 44 Materia, 44 Meccanismo, 12 Controcampo, con codici e testi identici al paragrafo 9.
- [ ] Il testo delle carte è di almeno 9 pt, su pannello pieno, con contrasto di almeno 4,5:1.
- [ ] Ogni famiglia è riconoscibile anche senza colore (icona e nome nel piede della carta).
- [ ] Le immagini generate non contengono lettere né marchi.
- [ ] Ogni distretto del tabellone ha un'area libera per le coppie di carte, di almeno 140 × 95 mm.
- [ ] Presenza è l'unico distretto senza neon; Controcampo l'unico con il glitch.
- [ ] Dorsi diversi e riconoscibili per i tre mazzi.
- [ ] Regolamento leggibile anche nella versione chiara.
