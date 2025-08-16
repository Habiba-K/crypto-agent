import requests
symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "SOLUSDT", "DOGEUSDT", "AVAXUSDT", "DOTUSDT", "LINKUSDT"]
for symbol in symbols:
    r = requests.get(f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}")
    print(r.status_code, r.json())