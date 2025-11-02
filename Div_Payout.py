# pip install yfinance pandas
import yfinance as yf
import pandas as pd

def net_income_series(ticker, start_year=2016, end_year=2024):
    tk = yf.Ticker(ticker)

    inc = tk.income_stmt  # Income Statement anual

    if inc is None or inc.empty:
        raise RuntimeError("Sem dados disponíveis na API para este ticker.")

    # Normaliza possíveis nomes de 'Net Income'
    candidates = [
        "Net Income",
        "Net Income Common Stockholders",
        "Net Income Applicable To Common Shares",
        "Net Income From Continuing Operations"
    ]
    ni_key = None
    for k in candidates:
        if k in inc.index:
            ni_key = k
            break
    if ni_key is None:
        raise RuntimeError("Não encontrei Net Income na DRE deste ticker.")

    net_income = inc.loc[ni_key].copy()

    # Converter colunas (datas) para anos
    net_income.index = [pd.to_datetime(c).year for c in net_income.index]

    # Filtra pelo intervalo desejado
    years = list(range(start_year, end_year + 1))
    results = []
    for y in years:
        if y in net_income.index:
            val = net_income.loc[y]
            results.append(f"{val:.0f}")  # inteiro, sem decimais
        else:
            results.append("")  # vazio se não houver dado

    return results

# ===== Exemplo: CTT Correios de Portugal (CTT.LS) =====
vals = net_income_series("CTT.LS", 2016, 2024)

# imprime cada ano em uma linha
for v in vals:
    print(v)
