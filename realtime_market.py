import yfinance as yf

STOCKS = {
    "BBCA.JK": "BBCA",
    "TLKM.JK": "TLKM",
    "BBRI.JK": "BBRI"
}

def get_trend_signal(ticker):
    data = yf.download(ticker, period="6mo", interval="1d", progress=False)

    if data.empty:
        return {"last_price": "-", "trend": "Data tidak tersedia", "confidence": "Low"}

    data["SMA20"] = data["Close"].rolling(window=20).mean()
    data["SMA50"] = data["Close"].rolling(window=50).mean()

    last_price = float(data["Close"].iloc[-1])
    sma20 = float(data["SMA20"].iloc[-1])
    sma50 = float(data["SMA50"].iloc[-1])

    if sma20 != sma20 or sma50 != sma50:
        return {"last_price": round(last_price, 2), "trend": "Data belum cukup", "confidence": "Low"}

    if last_price > sma20 and sma20 > sma50:
        trend = "Naik 📈"
        confidence = "Tinggi"
    elif last_price < sma20 and sma20 < sma50:
        trend = "Turun 📉"
        confidence = "Tinggi"
    else:
        trend = "Sideways ➖"
        confidence = "Sedang"

    return {"last_price": round(last_price, 2), "trend": trend, "confidence": confidence}

def get_all_market_trends():
    results = {}
    for ticker, name in STOCKS.items():
        results[name] = get_trend_signal(ticker)
    return results
