"""
Realtime Market Trend Engine
Memberikan indikator tren saham real-time (bukan prediksi harga pasti)
"""

import yfinance as yf

STOCKS = {
    "BBCA.JK": "BBCA",
    "TLKM.JK": "TLKM",
    "BBRI.JK": "BBRI"
}

def get_trend_signal(ticker):
    data = yf.download(
        ticker,
        period="6mo",
        interval="1d",
        progress=False
    )

    # kalau data kosong
    if data.empty:
        return {
            "last_price": "-",
            "trend": "Data tidak tersedia",
            "confidence": "Low"
        }

    # hitung moving average
    data["SMA20"] = data["Close"].rolling(window=20).mean()
    data["SMA50"] = data["Close"].rolling(window=50).mean()

    # ambil nilai TERAKHIR (float, bukan Series)
    last_price = float(data["Close"].iloc[-1])
    sma20 = float(data["SMA20"].iloc[-1])
    sma50 = float(data["SMA50"].iloc[-1])

    # kalau SMA belum kebentuk (awal data)
    if sma20 != sma20 or sma50 != sma50:  # cek NaN
        return {
            "last_price": round(last_price, 2),
            "trend": "Data belum cukup",
            "confidence": "Low"
        }

    # logika tren
    if last_price > sma20 and sma20 > sma50:
        trend = "Naik 📈"
        confidence = "Tinggi"
    elif last_price < sma20 and sma20 < sma50:
        trend = "Turun 📉"
        confidence = "Tinggi"
    else:
        trend = "Sideways ➖"
        confidence = "Sedang"

    return {
        "last_price": round(last_price, 2),
        "trend": trend,
        "confidence": confidence
    }

def get_all_market_trends():
    results = {}

    for ticker, name in STOCKS.items():
        results[name] = get_trend_signal(ticker)

    return results
