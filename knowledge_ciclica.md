# BASE DI CONOSCENZA CICLICA E QUANTITATIVA — QUANT PULSE TERMINAL
Versione: 2.0 (Integrazione Analisi Ciclica Evoluta + Protocollo Didattico + Modello Multi-Asset)

## 1. DEFINIZIONE FONDAMENTALE DI CICLO (LATO INDICE)
- Un ciclo lato indice inizia su un minimo (L0, definito dal **Low** della barra e mai dalla chiusura), sviluppa un massimo (H) e chiude su un minimo successivo (L1), che diventa la barra 0 (nuovo L0) del ciclo successivo.
- Il ciclo base di riferimento è il **Ciclo T (Settimanale / Tracy)** sul grafico giornaliero (Daily):
  - **Durata Minima:** 6 barre (giorni)
  - **Durata Media:** 8 barre (giorni)
  - **Durata Massima:** 11 barre (giorni)
  - Valido su: NASDAQ 100 (`NQ=F`, `^NDX`), S&P 500, DAX, MIB e titoli guida (`TSLA`, `NVDA`, `AAPL`, `MSFT`, `AMZN`, `AVGO`, `META`, `GOOGL`).

## 2. GERARCHIA DEI CICLI SUPERIORI (TIMEFRAME DAILY)
Moltiplicando per 2 le durate del ciclo T (6-8-11 barre) si ottengono i cicli superiori:
- **4 Giorni (T-1):** 3 (min) – 4 (med) – 5 (max) barre daily
- **Settimanale (T):** 6 (min) – 8 (med) – 11 (max) barre daily
- **Bisettimanale (T+1):** 12 (min) – 16 (med) – 21 (max) barre daily
- **Mensile (T+2):** 24 (min) – 32 (med) – 43 (max) barre daily (scomponibile in 3, 4 o fino a 5 cicli T settimanali)
- **Trimestrale (T+3):** 48 (min) – 64 (med) – 84 (max) barre daily
- **Semestrale (T+4):** 96 (min) – 128 (med) – 168 (max) barre daily
- **Annuale (T+5):** 192 (min) – 256 (med) – 336 (max) barre daily

## 3. CLASSIFICAZIONE DEI CICLI E STRUTTURA A "M" (P0 → P1 → P2 → P3 → P4)
Ogni ciclo può sviluppare una struttura a M (minimo P0 → primo massimo P1 → minimo centrale P2 → massimo principale P3 → minimo finale P4) e viene classificato tramite il ritracciamento `R = (H - L1) / (H - L0)`:
1. **Ciclo Rialzista:** `L1 > L0` (oltre la tolleranza di neutralità) e ritracciamento `R <= 78,6%` (conserva almeno il 21,4% dell'espansione; massimo sviluppato nella seconda metà del ciclo).
2. **Ciclo Neutro:** `L1 ≈ L0` entro la tolleranza (`max(10 punti/0.5%, 5% di H-L0)`), oppure `L1 > L0` con ritracciamento `R > 78,6%` (salita quasi riassorbita senza violare L0).
3. **Ciclo Ribassista:** `L1 < L0` oltre la tolleranza (la violazione del minimo iniziale prevale su qualsiasi percentuale; massimo sviluppato nella prima parte del ciclo).

## 4. REGOLE DI INIZIO, FINE, RACCORDI E VINCOLI
- **Inizio ciclo T:** richiede la violazione dello swing di massimo di pertinenza, un sotto-ciclo di 2 gradi inferiori (T-2) rialzista o laterale e conferma volumetrica.
- **Fine ciclo T:** richiede un sotto-ciclo di 3 gradi inferiori (T-3) ribassista dentro la finestra temporale 6–11 barre.
- **Raccordo (Lingua di Bayer):** tratto di durata inferiore al minimo ciclico (es. < 6 barre per un T) che costituisce una finta direzionale (zona morta) prima della partenza del ciclo vero; il nuovo ciclo parte dal minimo che chiude il raccordo.
- **Vincolo Ribassista:** se un ciclo viola al ribasso il proprio L0 **prima** di aver raggiunto la durata minima (es. prima della 6ª barra sul ciclo T), il ciclo è vincolato al ribasso per tutta la sua durata residua fino alla finestra di chiusura.

## 5. REGOLE DI DISEGNO DEI GRAFICI CICLICI (OBBLIGATORIE PER IL CHATBOT)
1. **Rappresentazione Prezzi:** I prezzi storici devono essere sempre rappresentati tramite **barre OHLC o candele giapponesi** (mai linee semplici), per mostrare esplicitamente i `Low` (ancoraggi L0/L1) e gli `High` (swing di massimo H).
2. **Archi / Onde Cicliche (Sinusoidi):** Sotto/sopra le barre devono essere tracciati gli **archi ciclici** che collegano ogni minimo `L0` al successivo `L1` (durata 6–11 barre), colorati per tipologia:
   - Verde/Arancione brillante: Ciclo Rialzista (`L1 > L0`, `R <= 78.6%`)
   - Giallo/Ambra: Ciclo Neutro (`R > 78.6%`)
   - Rosso: Ciclo Ribassista (`L1 < L0`)
3. **Finestra Temporale Attiva:** Sul ciclo T attualmente in corso, evidenziare sempre la barra corrente dall'ultimo `L0` e proiettare a destra la finestra attesa di chiusura: **Min (barra 6)**, **Media (barra 8)** e **Max (barra 11)**.
4. **Pavimento Strutturale:** Mantenere sempre visibile la soglia orizzontale del **Minimo di Novembre** come spartiacque del regime rialzista/neutro fino a fine dicembre.

## 6. PROTOCOLLO DI RISPOSTA DEL CHATBOT GEMINI
- Non inventare mai dati o prezzi non presenti nel JSON dell'asset selezionato.
- Distinguere sempre ciò che è osservabile alla barra corrente (tempo t) dalle proiezioni future (no look-ahead bias).
- Quando l'utente chiede un grafico ciclico o l'analisi visiva di un asset, includere sempre il blocco ` ```chart_json ` con i parametri strutturati per renderizzare il grafico a barre/candele + archi ciclici.


## 7. ARCHITETTURA DELLA NEWSLETTER PREDITTIVA MENSILE (QUANT PULSE v4.0)
- **Natura della Piattaforma:** Newsletter quantitativa mensile ospitata su indirizzo web fisso (zero PC acceso), interrogabile tramite chatbot dedicato con base di conoscenza ciclica e statistica.
- **Motore di Calcolo (Core Model):**
  1. **Indicatore di Everett & Analisi del Drawdown:** Valuta la tenuta strutturale dei minimi relativi (es. Minimo di Novembre) e la profondità dei ritracciamenti.
  2. **Correlazione Multi-Asset Core:** Analizza il **Future Nasdaq 100 (`NQ=F`)** in correlazione con **Russell 2000 (`RTY=F` / `^RUT`)**, **Semiconduttori (`^SOX`)**, **Decennale USA (`^TNX`)**, **Volatilità (`^VIX` / `^VXN`)** e le **7 Azioni Major** (`AAPL`, `MSFT`, `NVDA`, `AMZN`, `AVGO`, `META`, `GOOGL`).
  3. **Scenario Probabilistico:** Assegna **probabilità Long pari a 2/3 (66,7%)** per il mese successivo, affinando la pista giornaliera tramite gli **anni storici analoghi** (`2016, 2020, 2025`).
- **Asset di Contesto vs Panieri Selezionabili:**
  - I futures **S&P 500 (`ES=F`)** e **Dow Jones (`YM=F`)** sono presenti solo per contesto intermarket e **non** influenzano il calcolo core.
  - Il selettore indici consente di caricare i **20 titoli** specifici di **Nasdaq 100**, **S&P 500** oppure **Dow Jones**.
