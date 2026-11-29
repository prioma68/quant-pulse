# QUANT PULSE AI v4.1 — Dashboard Quantitativa Multi-Asset & Assistente AI

**Autore:** Andrea Priolo — *MSc in Finance (MOSFI) & BSc in Economia e Management, LUISS Guido Carli (Roma)*  
**Demo Live:** [https://prioma68.github.io/quant-pulse/](https://prioma68.github.io/quant-pulse/)

## Architettura della Pipeline (100% Automatizzata & Serverless)
- **Frontend & Hosting:** Single-page web app (`index.html`) pubblicata gratuitamente su **GitHub Pages**.
- **Motore Dati Python (`update_data.py`):** scarica e analizza serie storiche OHLCV dal 2000 ad oggi per **590+ strumenti** (S&P 500, Nasdaq 100, Dow 30, DAX 30, Large Cap Italia >10 Mld €, 11 ETF di Settore USA, indici e futures macro) con mappa settoriale statica per i listini europei.
- **Automazione CI/CD (`.github/workflows/auto_update.yml`):** **GitHub Actions** esegue lo script in automatico due volte al giorno (**06:30** e **18:00 CET**) e aggiorna `dashboard_web_ready.json` senza intervento manuale.
- **Assistente AI & Sicurezza:** chatbot integrato con **Gemini API** (fallback multi-modello) e Knowledge Base proprietaria (`knowledge_ciclica.md`), instradato tramite proxy serverless su **Cloudflare Workers** (`quant-pulse-ai.mauricepriolo.workers.dev`) con restrizione CORS al dominio ufficiale e chiave cifrata lato server.

## Funzionalità Principali
- **Regime Score Ortogonale Dinamico (0–100):** calcolato su 4 pilastri (`^NDX`, `^RUT`, `RSP`, `^SOX`, `^VIX`, `^TNX`).
- **Proiezioni Rolling a 1 Mese:** analoghi storici settimanali con fascia *Normale / Picco Max / Picco Min*.
- **Analisi Ciclica & Volume Profile:** rilevamento automatico Cicli T e livelli POC (storico, 1Y, 3M), HVN e LVN stile TradingView.
- **Radar Rischio Macro & Portafoglio:** calendario FOMC, monitoraggio Magnifiche 7, Futures, Top 20 e simulatore portafoglio locale.
