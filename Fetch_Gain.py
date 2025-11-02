import pandas as pd
import yfinance as yf
from itertools import product

# ======= CONFIG =======
START_YEAR = 2016
END_YEAR = 2024

# Mapeie "Nome da Empresa" -> "ticker .LS"
TICKERS_PT = {
    # exemplos pedidos
    "ALTRI SGPS": "ALTR.LS",
    "CORTICEIRA_AMORIM": "COR.LS",
    "Jerónimo Martins": "JMT.LS",
    "NOS_SGPS": "NOS.LS",
    "REN": "RENE.LS",
}   

OUT_CSV = "pt_annual_prices_2016_2024.csv"
# ======================

def fetch_daily_all(ticker_map, start_year, end_year):
    start = f"{start_year}-01-01"
    end = f"{end_year}-12-31"
    data = yf.download(
        tickers=list(ticker_map.values()),
        start=start,
        end=end,
        interval="1d",
        group_by="ticker",
        auto_adjust=False,
        progress=False,
        threads=True,
    )
    return data

def annual_open_close_from_daily(data, company, ticker):
    # Suporta retorno com MultiIndex (vários tickers) ou single (um ticker)
    try:
        df_t = data.xs(ticker, level=0, axis=1).copy() if isinstance(data.columns, pd.MultiIndex) else data.copy()
    except KeyError:
        return pd.DataFrame(columns=["Company", "Year", "Price_Begin", "Price_End"])
    if df_t.empty:
        return pd.DataFrame(columns=["Company", "Year", "Price_Begin", "Price_End"])

    df_t = df_t.reset_index().rename(columns={"Date": "date"})
    df_t["Year"] = df_t["date"].dt.year

    # Primeiro pregão (Open) e último pregão (Close) por ano
    first_by_year = (
        df_t.sort_values(["Year", "date"])
            .groupby("Year", as_index=False)
            .first()[["Year", "Open"]]
            .rename(columns={"Open": "Price_Begin"})
    )
    last_by_year = (
        df_t.sort_values(["Year", "date"])
            .groupby("Year", as_index=False)
            .last()[["Year", "Close"]]
            .rename(columns={"Close": "Price_End"})
    )

    annual = pd.merge(first_by_year, last_by_year, on="Year", how="outer")
    annual["Company"] = company
    # restringe ao intervalo de anos desejado
    annual = annual[(annual["Year"] >= START_YEAR) & (annual["Year"] <= END_YEAR)]
    return annual[["Company", "Year", "Price_Begin", "Price_End"]]

def main():
    # baixa diários de uma vez
    daily = fetch_daily_all(TICKERS_PT, START_YEAR, END_YEAR)

    # grade completa Company x Year para garantir linhas mesmo sem dado
    companies = list(TICKERS_PT.keys())
    years = list(range(START_YEAR, END_YEAR + 1))
    base = pd.DataFrame(product(companies, years), columns=["Company", "Year"])

    # calcula open/close por empresa
    pieces = []
    for company, ticker in TICKERS_PT.items():
        pieces.append(annual_open_close_from_daily(daily, company, ticker))
    annual_all = pd.concat(pieces, ignore_index=True) if pieces else pd.DataFrame(columns=["Company","Year","Price_Begin","Price_End"])

    # faz left-join na grade completa para manter todas as combinações
    out = base.merge(annual_all, on=["Company", "Year"], how="left")

    # Capital_Gain_% (retorno dentro do ano: abertura → fechamento)
    out["Capital_Gain_%"] = ((out["Price_End"] - out["Price_Begin"]) / out["Price_Begin"]) * 100

    # ordena e salva
    out = out.sort_values(["Company", "Year"]).reset_index(drop=True)
    out.to_csv(OUT_CSV, index=False)
    print(f"Saved: {OUT_CSV}")
    print(out.head(20))

if __name__ == "__main__":
    main()
