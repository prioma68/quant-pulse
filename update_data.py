# Copyright (c) 2026 Andrea Priolo — MSc in Finance (MOSFI) & BSc in Economia e Management, LUISS Guido Carli (Roma).
# Motore dati automatico Quant Pulse AI v4.1 (USA + DAX 30 + Italia >10B + 11 ETF Settore + Mappa Statica EU)
import os, json, datetime, requests
from io import StringIO
from concurrent.futures import ThreadPoolExecutor
import yfinance as yf
import pandas as pd
import numpy as np

print("1. Recupero listini ufficiali (Dow 30, Nasdaq 100, S&P 500, DAX 30, Italia >10B, 11 ETF Settore)...")

dow_tickers = [
    "AAPL", "AMGN", "AMZN", "AXP", "BA", "CAT", "CRM", "CSCO", "CVX", "DIS",
    "GS", "HD", "HON", "IBM", "JNJ", "JPM", "KO", "MCD", "MMM", "MRK",
    "MSFT", "NKE", "NVDA", "PG", "SHW", "TRV", "UNH", "V", "VZ", "WMT"
]

dax30_tickers = [
    "SAP.DE", "SIE.DE", "ALV.DE", "DTE.DE", "AIR.DE", "MUV2.DE", "MBG.DE", "BMW.DE",
    "VOW3.DE", "IFX.DE", "BAS.DE", "ADS.DE", "DHL.DE", "DB1.DE", "DBK.DE", "RHM.DE",
    "ENR.DE", "MRK.DE", "EOAN.DE", "BAYN.DE", "BEI.DE", "SHL.DE", "HEN3.DE", "HNR1.DE",
    "DTG.DE", "CBK.DE", "MTX.DE", "HEI.DE", "FRE.DE", "CON.DE"
]

italia_10b_tickers = [
    "ISP.MI", "UCG.MI", "ENEL.MI", "RACE.MI", "ENI.MI", "G.MI", "STLAM.MI", "PRY.MI",
    "PST.MI", "LDO.MI", "TRN.MI", "SRG.MI", "FBK.MI", "MONC.MI", "BAMI.MI", "MB.MI",
    "TEN.MI", "BMPS.MI", "UNI.MI", "BPE.MI", "REC.MI", "INW.MI", "SPM.MI"
]

sp500_url = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"
sp500_df = pd.read_csv(sp500_url)
sp500_df["Symbol_Clean"] = sp500_df["Symbol"].astype(str).str.replace(".", "-", regex=False).str.strip()
sp500_tickers = sp500_df["Symbol_Clean"].dropna().tolist()

sector_map, industry_map = {}, {}
sec_col = "GICS Sector" if "GICS Sector" in sp500_df.columns else ("Sector" if "Sector" in sp500_df.columns else None)
ind_col = "GICS Sub-Industry" if "GICS Sub-Industry" in sp500_df.columns else None
for _, row in sp500_df.iterrows():
    sym = row["Symbol_Clean"]
    if sec_col and pd.notna(row[sec_col]):
        sector_map[sym] = str(row[sec_col]).strip()
    if ind_col and pd.notna(row[ind_col]):
        industry_map[sym] = str(row[ind_col]).strip()

industry_map["AMZN"] = "Internet Retail / Commercio Online"

# Mappa statica Settore & Industria per DAX 30 (Germania) e Italia Large Cap (>10 Mld €)
EU_STATIC_META = {
    "SAP.DE":  ("Information Technology", "Application Software"),
    "SIE.DE":  ("Industrials", "Industrial Conglomerates"),
    "ALV.DE":  ("Financials", "Multi-line Insurance"),
    "DTE.DE":  ("Communication Services", "Integrated Telecom"),
    "AIR.DE":  ("Industrials", "Aerospace & Defense"),
    "MUV2.DE": ("Financials", "Reinsurance"),
    "MBG.DE":  ("Consumer Discretionary", "Automobile Manufacturers"),
    "BMW.DE":  ("Consumer Discretionary", "Automobile Manufacturers"),
    "VOW3.DE": ("Consumer Discretionary", "Automobile Manufacturers"),
    "IFX.DE":  ("Information Technology", "Semiconductors"),
    "BAS.DE":  ("Materials", "Diversified Chemicals"),
    "ADS.DE":  ("Consumer Discretionary", "Apparel & Footwear"),
    "DHL.DE":  ("Industrials", "Air Freight & Logistics"),
    "DB1.DE":  ("Financials", "Financial Exchanges & Data"),
    "DBK.DE":  ("Financials", "Diversified Banks"),
    "RHM.DE":  ("Industrials", "Aerospace & Defense"),
    "ENR.DE":  ("Industrials", "Heavy Electrical Equipment"),
    "MRK.DE":  ("Health Care", "Pharmaceuticals & Life Sciences"),
    "EOAN.DE": ("Utilities", "Multi-Utilities"),
    "BAYN.DE": ("Health Care", "Pharmaceuticals & Crop Science"),
    "BEI.DE":  ("Consumer Staples", "Personal Care Products"),
    "SHL.DE":  ("Health Care", "Health Care Equipment"),
    "HEN3.DE": ("Consumer Staples", "Household Products"),
    "HNR1.DE": ("Financials", "Reinsurance"),
    "DTG.DE":  ("Industrials", "Commercial Vehicles & Trucks"),
    "CBK.DE":  ("Financials", "Diversified Banks"),
    "MTX.DE":  ("Industrials", "Aerospace & Defense"),
    "HEI.DE":  ("Materials", "Construction Materials"),
    "FRE.DE":  ("Health Care", "Health Care Services"),
    "CON.DE":  ("Consumer Discretionary", "Auto Parts & Equipment"),
    "ISP.MI":   ("Financials", "Diversified Banks"),
    "UCG.MI":   ("Financials", "Diversified Banks"),
    "ENEL.MI":  ("Utilities", "Electric Utilities"),
    "RACE.MI":  ("Consumer Discretionary", "Luxury Automobiles"),
    "ENI.MI":   ("Energy", "Integrated Oil & Gas"),
    "G.MI":     ("Financials", "Multi-line Insurance"),
    "STLAM.MI": ("Consumer Discretionary", "Automobile Manufacturers"),
    "PRY.MI":   ("Industrials", "Electrical Cables & Equipment"),
    "PST.MI":   ("Financials", "Financial & Postal Services"),
    "LDO.MI":   ("Industrials", "Aerospace & Defense"),
    "TRN.MI":   ("Utilities", "Electric Transmission"),
    "SRG.MI":   ("Utilities", "Gas Utilities & Infrastructure"),
    "FBK.MI":   ("Financials", "Wealth Management & Banking"),
    "MONC.MI":  ("Consumer Discretionary", "Luxury Apparel"),
    "BAMI.MI":  ("Financials", "Regional Banks"),
    "MB.MI":    ("Financials", "Investment Banking"),
    "TEN.MI":   ("Energy", "Oil & Gas Equipment"),
    "BMPS.MI":  ("Financials", "Regional Banks"),
    "UNI.MI":   ("Financials", "Multi-line Insurance"),
    "BPE.MI":   ("Financials", "Regional Banks"),
    "REC.MI":   ("Health Care", "Pharmaceuticals"),
    "INW.MI":   ("Communication Services", "Telecom Tower Infrastructure"),
    "SPM.MI":   ("Energy", "Oil & Gas Services"),
}
for sym, (sec, ind) in EU_STATIC_META.items():
    sector_map[sym] = sec
    industry_map[sym] = ind

try:
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get("https://en.wikipedia.org/wiki/Nasdaq-100", headers=headers, timeout=10)
    ndx_tables = pd.read_html(StringIO(resp.text))
    ndx_df = next(t for t in ndx_tables if any(c in t.columns for c in ["Ticker", "Symbol"]) and len(t) >= 90)
    col_ndx = "Ticker" if "Ticker" in ndx_df.columns else "Symbol"
    ndx_tickers = [str(s).replace(".", "-").strip() for s in ndx_df[col_ndx].dropna().tolist()]
except Exception:
    ndx_tickers = [
        "AAPL", "ABNB", "ADBE", "ADI", "ADP", "ADSK", "AEP", "AMAT", "AMD", "AMGN",
        "AMZN", "ANSS", "APP", "ARM", "ASML", "AVGO", "AXON", "AZN", "BIIB", "BKNG",
        "BKR", "CCEP", "CDNS", "CDW", "CEG", "CHTR", "CMCSA", "COST", "CPRT", "CRWD",
        "CSCO", "CSGP", "CSX", "CTAS", "CTSH", "DASH", "DDOG", "DXCM", "EA", "EXC",
        "FANG", "FAST", "FTNT", "GEHC", "GFS", "GILD", "GOOG", "GOOGL", "HON", "IDXX",
        "INTC", "INTU", "ISRG", "KDP", "KHC", "KLAC", "LIN", "LRCX", "LULU", "MAR",
        "MCHP", "MDB", "MDLZ", "MELI", "META", "MNST", "MRVL", "MSFT", "MU", "NFLX",
        "NVDA", "NXPI", "ODFL", "ON", "ORLY", "PANW", "PAYX", "PCAR", "PDD", "PEP",
        "PLTR", "PYPL", "QCOM", "REGN", "ROP", "ROST", "SBUX", "SNPS", "TEAM", "TMUS",
        "TSLA", "TTD", "TTWO", "TXN", "VRSK", "VRTX", "WBD", "WDAY", "XEL", "ZS"
    ]

SECTOR_ETFS = {
    "XLK":  ("XLK",  "XLK — Technology (Tecnologia)", "ETF di Settore", "Information Technology"),
    "XLF":  ("XLF",  "XLF — Financials (Finanziari)", "ETF di Settore", "Financials"),
    "XLE":  ("XLE",  "XLE — Energy (Energia)", "ETF di Settore", "Energy"),
    "XLV":  ("XLV",  "XLV — Health Care (Salute)", "ETF di Settore", "Health Care"),
    "XLY":  ("XLY",  "XLY — Consumer Discretionary (Consumi Discrezionali)", "ETF di Settore", "Consumer Discretionary"),
    "XLP":  ("XLP",  "XLP — Consumer Staples (Consumi Base)", "ETF di Settore", "Consumer Staples"),
    "XLI":  ("XLI",  "XLI — Industrials (Industriali)", "ETF di Settore", "Industrials"),
    "XLU":  ("XLU",  "XLU — Utilities (Servizi Pubblici)", "ETF di Settore", "Utilities"),
    "XLB":  ("XLB",  "XLB — Materials (Materiali)", "ETF di Settore", "Materials"),
    "XLRE": ("XLRE", "XLRE — Real Estate (Immobiliare)", "ETF di Settore", "Real Estate"),
    "XLC":  ("XLC",  "XLC — Communication Services (Comunicazioni)", "ETF di Settore", "Communication Services")
}

MACRO_INDICES = {
    "NASDAQ100_FUT": ("NQ=F", "Nasdaq 100 Future (NQ=F)", "CORE"),
    "NASDAQ100_IDX": ("^NDX", "Nasdaq 100 Index (^NDX)", "CORE"),
    "SOX_SEMICONDUCTORS": ("^SOX", "PHLX Semiconductor (^SOX)", "CORE"),
    "SP500_EQ_WEIGHT": ("RSP", "S&P 500 Equal Weight (RSP)", "CORE"),
    "SP500_IDX": ("^GSPC", "S&P 500 Index (^GSPC)", "CONTEXT_ONLY"),
    "SP500_FUT": ("ES=F", "S&P 500 Future (ES=F)", "CONTEXT_ONLY"),
    "DOWJONES_IDX": ("^DJI", "Dow Jones Index (^DJI)", "CONTEXT_ONLY"),
    "DOWJONES_FUT": ("YM=F", "Dow Jones Future (YM=F)", "CONTEXT_ONLY"),
    "RUSSELL2000_INDEX": ("^RUT", "Russell 2000 Index (^RUT)", "CORE"),
    "RUSSELL2000_FUT": ("RTY=F", "Russell 2000 Future (RTY=F)", "CORE"),
    "VIX": ("^VIX", "CBOE Volatility VIX", "CORE"),
    "VXN_NASDAQ_VOL": ("^VXN", "Nasdaq Volatility VXN", "CORE"),
    "US10Y_YIELD": ("^TNX", "US 10Y Treasury Yield", "CORE"),
    "GOLD_FUT": ("GC=F", "Gold Future (GC=F)", "CONTEXT_ONLY"),
    "OIL_WTI": ("CL=F", "Crude Oil WTI (CL=F)", "CONTEXT_ONLY"),
    "EURUSD": ("EURUSD=X", "EUR / USD", "CONTEXT_ONLY"),
    "BITCOIN": ("BTC-USD", "Bitcoin (BTC-USD)", "CONTEXT_ONLY"),
    "DAX_IDX": ("^GDAXI", "DAX 40 Index (^GDAXI)", "CONTEXT_ONLY"),
    "FTSEMIB_IDX": ("FTSEMIB.MI", "FTSE MIB Index (FTSEMIB.MI)", "CONTEXT_ONLY")
}

TICKERS = {k: v[0] for k, v in MACRO_INDICES.items()}
for k, v in SECTOR_ETFS.items():
    TICKERS[k] = v[0]
all_stocks = sorted(set(dow_tickers + ndx_tickers + sp500_tickers + dax30_tickers + italia_10b_tickers))
for t in all_stocks:
    if t not in TICKERS.values():
        TICKERS[t] = t

missing_meta = [t for t in all_stocks if t not in sector_map or t not in industry_map]
if missing_meta:
    def fetch_meta(sym):
        try:
            inf = yf.Ticker(sym).info
            return sym, inf.get("sector", "Altro"), inf.get("industry", "N/D")
        except Exception:
            return sym, "Altro", "N/D"
    with ThreadPoolExecutor(max_workers=10) as ex:
        for sym, sec, ind in ex.map(fetch_meta, missing_meta):
            if sym not in sector_map and sec: sector_map[sym] = sec
            if sym not in industry_map and ind: industry_map[sym] = ind

membership = {
    "DOW_30": dow_tickers,
    "NASDAQ_100": ndx_tickers,
    "SP_500": sp500_tickers,
    "DAX_30": dax30_tickers,
    "ITALIA_10B": italia_10b_tickers,
    "SECTOR_ETFS": list(SECTOR_ETFS.keys())
}

all_yf_symbols = list(TICKERS.values())
print(f"2. Download OHLCV 2000-oggi per {len(all_yf_symbols)} strumenti...")

raw_data = yf.download(
    all_yf_symbols, start="2000-01-01", interval="1d",
    group_by="ticker", threads=True, progress=False, auto_adjust=False
)

def calc_volume_nodes_tv(sub_df, num_bins=36):
    if sub_df is None or len(sub_df) < 10:
        return [], []
    lows = sub_df["Low"].values.astype(float)
    highs = sub_df["High"].values.astype(float)
    vols = sub_df["Volume"].values.astype(float)
    p_min, p_max = float(np.nanmin(lows)), float(np.nanmax(highs))
    if not np.isfinite(p_min) or not np.isfinite(p_max) or p_max <= p_min:
        return [], []
    step = (p_max - p_min) / num_bins
    bins = np.zeros(num_bins, dtype=float)
    use_vol = float(np.nansum(vols)) > 0
    for lo, hi, v in zip(lows, highs, vols):
        w = v if use_vol else 1.0
        if not np.isfinite(lo) or not np.isfinite(hi) or w <= 0:
            continue
        i0 = max(0, min(num_bins - 1, int((lo - p_min) / step)))
        i1 = max(0, min(num_bins - 1, int((hi - p_min) / step)))
        bins[i0 : i1 + 1] += w / (i1 - i0 + 1)
    mean_v = float(np.mean(bins))
    if mean_v <= 0:
        return [], []
    hvn, lvn = [], []
    for idx in np.argsort(bins)[::-1]:
        if bins[idx] < mean_v * 1.25:
            break
        if all(abs(int(idx) - h["_i"]) >= 3 for h in hvn):
            lo_z, hi_z = round(p_min + idx * step, 2), round(p_min + (idx + 1) * step, 2)
            hvn.append({"_i": int(idx), "lo": lo_z, "hi": hi_z, "mid": round((lo_z + hi_z) / 2, 2)})
        if len(hvn) >= 2:
            break
    for idx in sorted(range(2, num_bins - 2), key=lambda k: bins[k]):
        if bins[idx] > mean_v * 0.60:
            break
        if all(abs(int(idx) - l["_i"]) >= 3 for l in lvn):
            lo_z, hi_z = round(p_min + idx * step, 2), round(p_min + (idx + 1) * step, 2)
            lvn.append({"_i": int(idx), "lo": lo_z, "hi": hi_z, "mid": round((lo_z + hi_z) / 2, 2)})
        if len(lvn) >= 2:
            break
    for z in hvn: z.pop("_i", None)
    for z in lvn: z.pop("_i", None)
    return hvn, lvn

def calc_poc_tv(sub_df, num_bins=36):
    if sub_df is None or len(sub_df) < 5:
        return None
    lows = sub_df["Low"].values.astype(float)
    highs = sub_df["High"].values.astype(float)
    vols = sub_df["Volume"].values.astype(float)
    p_min, p_max = float(np.nanmin(lows)), float(np.nanmax(highs))
    if not np.isfinite(p_min) or not np.isfinite(p_max) or p_max <= p_min:
        return round(p_min, 2) if np.isfinite(p_min) else None
    step = (p_max - p_min) / num_bins
    bins = np.zeros(num_bins, dtype=float)
    use_vol = float(np.nansum(vols)) > 0
    for lo, hi, v in zip(lows, highs, vols):
        w = v if use_vol else 1.0
        if not np.isfinite(lo) or not np.isfinite(hi) or w <= 0:
            continue
        i0 = max(0, min(num_bins - 1, int((lo - p_min) / step)))
        i1 = max(0, min(num_bins - 1, int((hi - p_min) / step)))
        bins[i0 : i1 + 1] += w / (i1 - i0 + 1)
    best_idx = int(np.argmax(bins))
    return round(p_min + (best_idx + 0.5) * step, 2)

def detect_t_cycles(ohlc_list):
    n = len(ohlc_list)
    if n < 15:
        return [], {"bars_elapsed": 0, "l0_date": "", "l0_val": 0.0}
    lows = [b["l"] for b in ohlc_list]
    highs = [b["h"] for b in ohlc_list]
    pivots, i = [0], 0
    while i < n - 6:
        win_start, win_end = i + 6, min(n, i + 12)
        if win_start >= win_end:
            break
        nxt = win_start + int(np.argmin(lows[win_start:win_end]))
        pivots.append(nxt)
        i = nxt
    cycles = []
    for k in range(len(pivots) - 1):
        i0, i1 = pivots[k], pivots[k + 1]
        l0, l1 = lows[i0], lows[i1]
        h_val = max(highs[i0:i1 + 1])
        ctype = "Rialzista" if l1 > l0 * 1.002 else ("Ribassista" if l1 < l0 * 0.998 else "Neutro")
        cycles.append({
            "num": k + 1, "i0": i0, "i1": i1, "bars": i1 - i0,
            "l0": round(l0, 2), "l1": round(l1, 2), "h": round(h_val, 2), "type": ctype
        })
    last_p = pivots[-1]
    return cycles, {"bars_elapsed": (n - 1) - last_p, "l0_date": ohlc_list[last_p]["t"], "l0_val": round(lows[last_p], 2)}

print("3. Elaborazione analoghi rolling, piste giornaliere, cicli T e volumi...")
assets_out = {}
avail_tickers = set(raw_data.columns.get_level_values(0))

today_dt = datetime.date.today()
dec_dates = pd.bdate_range(start=today_dt + datetime.timedelta(days=1), periods=22)
dec_date_strs = [d.strftime("%Y-%m-%d") for d in dec_dates]
n_dec = len(dec_date_strs)
MESI_IT = ["", "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno", "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre"]
ref_mid_dt = dec_dates[min(10, len(dec_dates) - 1)].date()
forecast_month_label = f"{MESI_IT[ref_mid_dt.month]} {ref_mid_dt.year}"
forecast_ym = f"{ref_mid_dt.year}-{ref_mid_dt.month:02d}"

for name, ticker in TICKERS.items():
    try:
        if ticker not in avail_tickers:
            continue
        df = raw_data[ticker].dropna(subset=["Close"]).reset_index()
        if len(df) < 260:
            continue

        df["Date_dt"] = pd.to_datetime(df["Date"]).dt.tz_localize(None)
        df["Year"] = df["Date_dt"].dt.year
        df["Date_str"] = df["Date_dt"].dt.strftime("%Y-%m-%d")
        df["Week_Fri"] = df["Date_dt"].dt.to_period("W-FRI").dt.end_time.dt.date
        df["Range_Pt"] = (df["High"] - df["Low"]).round(2)
        df["Volume"] = df["Volume"].fillna(0).astype(int)

        w_df = df.groupby("Week_Fri").agg(Close=("Close", "last")).reset_index()
        w_df["Year"] = pd.to_datetime(w_df["Week_Fri"]).dt.year

        anchor_val = round(float(df["Close"].iloc[-1]), 2)
        curr_year = int(df["Year"].iloc[-1])
        year_open = float(df[df["Year"] == curr_year]["Open"].iloc[0])
        ytd_pct = round(((anchor_val - year_open) / year_open) * 100, 2)

        nov_df = df.tail(21)
        nov_low = round(float(nov_df["Low"].min()), 2) if not nov_df.empty else anchor_val
        nov_low_date = str(nov_df.loc[nov_df["Low"].idxmin(), "Date_str"]) if not nov_df.empty else str(df["Date_str"].iloc[-1])

        curr_w = w_df.tail(40).reset_index(drop=True)
        if len(curr_w) < 20:
            continue
        curr_norm = ((curr_w["Close"] - curr_w["Close"].iloc[0]) / curr_w["Close"].iloc[0]) * 100
        n_weeks = len(curr_norm)

        analog_ranking = []
        cand_years = sorted([y for y in w_df["Year"].unique() if 2000 <= y < curr_year])
        w_df_sorted = w_df.sort_values("Week_Fri").reset_index(drop=True)
        w_dates = pd.to_datetime(w_df_sorted["Week_Fri"])
        for yr in cand_years:
            ref_dt = pd.Timestamp(year=int(yr), month=min(12, df["Date_dt"].iloc[-1].month), day=min(28, df["Date_dt"].iloc[-1].day))
            end_candidates = w_df_sorted[w_dates <= ref_dt]
            if len(end_candidates) < n_weeks:
                continue
            end_pos = end_candidates.index[-1]
            sub_w = w_df_sorted.iloc[end_pos - n_weeks + 1 : end_pos + 1].reset_index(drop=True)
            if len(sub_w) < n_weeks:
                continue
            hist_norm = ((sub_w["Close"] - sub_w["Close"].iloc[0]) / sub_w["Close"].iloc[0]) * 100
            corr = np.corrcoef(curr_norm.values, hist_norm.values)[0, 1]
            if np.isnan(corr):
                corr = 0.0
            mae = np.mean(np.abs(curr_norm.values - hist_norm.values))
            dist_score = max(0.0, 100.0 - mae * 2.5)
            corr_score = ((corr + 1.0) / 2.0) * 100.0
            total_score = round(0.65 * corr_score + 0.35 * dist_score, 1)
            analog_ranking.append({"year": int(yr), "score": total_score, "corr": round(float(corr), 3), "hist_ytd": round(float(hist_norm.iloc[-1]), 2)})

        analog_ranking = sorted(analog_ranking, key=lambda x: x["score"], reverse=True)
        top6_years = [x["year"] for x in analog_ranking[:6]]
        top3_years = [x["year"] for x in analog_ranking[:3]]
        if not top3_years:
            continue

        dec_paths_pct, dec_paths_pts = {}, {}
        df_sorted = df.sort_values("Date_dt").reset_index(drop=True)
        for yr in top6_years:
            ref_d = pd.Timestamp(year=int(yr), month=min(12, df["Date_dt"].iloc[-1].month), day=min(28, df["Date_dt"].iloc[-1].day))
            past_d = df_sorted[df_sorted["Date_dt"] <= ref_d]
            if past_d.empty:
                continue
            d0_idx = past_d.index[-1]
            d0_close = float(df_sorted.loc[d0_idx, "Close"])
            nxt = df_sorted.iloc[d0_idx + 1 : d0_idx + 1 + n_dec].reset_index(drop=True)
            if nxt.empty:
                continue
            p_pct = [anchor_val * (float(c) / d0_close) for c in nxt["Close"]]
            p_pts = [anchor_val + (float(c) - d0_close) for c in nxt["Close"]]
            while len(p_pct) < n_dec:
                p_pct.append(p_pct[-1])
                p_pts.append(p_pts[-1])
            dec_paths_pct[yr] = p_pct[:n_dec]
            dec_paths_pts[yr] = p_pts[:n_dec]

        yrs_s = [y for y in top3_years if y in dec_paths_pct]
        yrs_a = [y for y in top6_years if y in dec_paths_pct]
        if not yrs_s or not yrs_a:
            continue

        mean_dec_pct = np.mean([dec_paths_pct[y] for y in yrs_s], axis=0)
        mean_dec_pts = np.mean([dec_paths_pts[y] for y in yrs_s], axis=0)
        env_max_pct = np.round(np.max([dec_paths_pct[y] for y in yrs_a], axis=0), 2).tolist()
        env_min_pct = np.round(np.min([dec_paths_pct[y] for y in yrs_a], axis=0), 2).tolist()
        env_max_pts = np.round(np.max([dec_paths_pts[y] for y in yrs_a], axis=0), 2).tolist()
        env_min_pts = np.round(np.min([dec_paths_pts[y] for y in yrs_a], axis=0), 2).tolist()

        avg_rng = float(df["Range_Pt"].tail(20).mean())
        def build_forecast_bars(closes):
            bars, prev_c = [], anchor_val
            for idx_b, c_val in enumerate(closes):
                o_val = prev_c
                bars.append({
                    "t": dec_date_strs[idx_b],
                    "o": round(float(o_val), 2), "h": round(float(max(o_val, c_val) + avg_rng * 0.25), 2),
                    "l": round(float(min(o_val, c_val) - avg_rng * 0.25), 2), "c": round(float(c_val), 2)
                })
                prev_c = c_val
            return bars

        dec_f_pct = build_forecast_bars(mean_dec_pct)
        dec_f_pts = build_forecast_bars(mean_dec_pts)

        tail_df = df.tail(252)
        ohlc_252 = [
            {
                "t": r["Date_str"], "o": round(float(r["Open"]), 2), "h": round(float(r["High"]), 2),
                "l": round(float(r["Low"]), 2), "c": round(float(r["Close"]), 2),
                "v": int(r["Volume"]), "r": round(float(r["Range_Pt"]), 2)
            }
            for _, r in tail_df.iterrows()
        ]
        cycles_t, active_t = detect_t_cycles(ohlc_252)
        poc_all = calc_poc_tv(df, num_bins=60)
        poc_1y  = calc_poc_tv(df.tail(252), num_bins=36)
        poc_3m  = calc_poc_tv(df.tail(63), num_bins=24)
        hvn_1y, lvn_1y = calc_volume_nodes_tv(df.tail(252), num_bins=36)
        max_1y_high = float(df.tail(252)["High"].max())
        drawdown_1y_pct = round(((anchor_val - max_1y_high) / max_1y_high) * 100, 2) if max_1y_high > 0 else 0.0

        vols_45 = [b["v"] for b in ohlc_252[-45:] if b["v"] > 0]
        vol_ratio = round((sum(vols_45[-5:]) / 5) / (sum(vols_45) / len(vols_45)), 2) if len(vols_45) >= 5 and sum(vols_45) > 0 else 1.0

        idx18 = min(14, n_dec - 1)
        if name in SECTOR_ETFS:
            label_str, role_str, sec_str, ind_str = SECTOR_ETFS[name][1], "SECTOR_ETF", SECTOR_ETFS[name][2], SECTOR_ETFS[name][3]
        elif name in MACRO_INDICES:
            label_str, role_str, sec_str, ind_str = MACRO_INDICES[name][1], MACRO_INDICES[name][2], "Macro / Indici", "Indice / Future"
        else:
            label_str, role_str, sec_str, ind_str = name, "STOCK", sector_map.get(name, "Altro"), industry_map.get(name, "N/D")

        assets_out[name] = {
            "label": label_str, "ticker": ticker, "role": role_str, "sector": sec_str, "industry": ind_str,
            "anchor_date": str(df["Date_str"].iloc[-1]), "anchor_close": anchor_val,
            "nov_low": nov_low, "nov_low_date": nov_low_date,
            "dist_above_nov_low_pct": round(((anchor_val - nov_low) / nov_low) * 100, 2),
            "ytd_pct": ytd_pct, "vol_ratio_5d": vol_ratio,
            "poc_all": poc_all, "poc_1y": poc_1y, "poc_3m": poc_3m,
            "hvn_1y": hvn_1y, "lvn_1y": lvn_1y, "drawdown_1y_pct": drawdown_1y_pct,
            "analog_ranking": analog_ranking[:6], "top6_analog_years": yrs_a, "top3_high_score_years": yrs_s,
            "target_18dic_pct": dec_f_pct[idx18]["c"], "target_31dic_pct": dec_f_pct[-1]["c"],
            "target_18dic_punti": dec_f_pts[idx18]["c"], "target_31dic_punti": dec_f_pts[-1]["c"],
            "env_max_pct": env_max_pct, "env_min_pct": env_min_pct,
            "env_max_pts": env_max_pts, "env_min_pts": env_min_pts,
            "ohlc": ohlc_252, "dec_forecast_pct": dec_f_pct, "dec_forecast_pts": dec_f_pts,
            "cycles_t": cycles_t, "active_t": active_t
        }
    except Exception:
        continue

def compute_dynamic_regime(assets):
    def ret10(k):
        a = assets.get(k)
        if not a or len(a.get("ohlc", [])) < 11:
            return None
        c0, c1 = a["ohlc"][-11]["c"], a["ohlc"][-1]["c"]
        return ((c1 - c0) / c0) * 100.0 if c0 else None

    ndx = assets.get("NASDAQ100_IDX") or assets.get("NASDAQ100_FUT")
    vix = assets.get("VIX")
    tnx = assets.get("US10Y_YIELD")
    score = 50.0
    if ndx:
        up = ((ndx["target_31dic_pct"] - ndx["anchor_close"]) / ndx["anchor_close"]) * 100.0 if ndx["anchor_close"] else 0.0
        score += 12.0 if up > 1.0 else (5.0 if up >= 0 else -12.0)
        score += 8.0 if ndx.get("dist_above_nov_low_pct", 0) > 1.5 else -8.0

    ndx10 = ret10("NASDAQ100_IDX") or ret10("NASDAQ100_FUT")
    rut10 = ret10("RUSSELL2000_INDEX") or ret10("RUSSELL2000_FUT")
    rsp10 = ret10("SP500_EQ_WEIGHT")
    sox10 = ret10("SOX_SEMICONDUCTORS")

    if ndx10 is not None and rut10 is not None:
        score += 10.0 if (rut10 - ndx10) >= 0 else -6.0
    if ndx10 is not None and rsp10 is not None:
        score += 10.0 if (rsp10 - ndx10) >= -0.5 else -6.0
    if ndx10 is not None and sox10 is not None:
        score += 8.0 if (sox10 - ndx10) >= 0 else -5.0
    if vix:
        v = vix["anchor_close"]
        score += 6.0 if v < 18 else (-8.0 if v > 22 else 0.0)
    if tnx:
        t = tnx["anchor_close"]
        score += 6.0 if t < 4.35 else (-8.0 if t > 4.60 else 0.0)

    score = round(max(5.0, min(98.0, score)), 1)
    prob_pct = round(max(20.0, min(85.0, 25.0 + score * 0.6)), 1)
    prob_str = f"Alta ({prob_pct}%)" if prob_pct >= 62 else (f"Moderata ({prob_pct}%)" if prob_pct >= 48 else f"Bassa / Cautela ({prob_pct}%)")
    return score, prob_str

dyn_regime_score, dyn_long_prob = compute_dynamic_regime(assets_out)
payload = {
    "regime_score": dyn_regime_score,
    "long_probability": dyn_long_prob,
    "anchor_date": str(datetime.date.today()),
    "forecast_month_label": forecast_month_label,
    "forecast_ym": forecast_ym,
    "total_assets": len(assets_out),
    "membership": membership,
    "assets": assets_out
}

with open("dashboard_web_ready.json", "w", encoding="utf-8") as f:
    json.dump(payload, f)

print(f"✅ Aggiornamento completato: {len(assets_out)} asset | Regime Score: {dyn_regime_score}/100 ({dyn_long_prob})")
