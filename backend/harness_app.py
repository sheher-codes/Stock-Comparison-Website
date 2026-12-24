"""
Local test harness only. It mirrors the response shape of the existing
StockAtlas /api/stocks route so trading.html can be tested end to end.
Your real app.py stays as it is; only register stockatlas_api.api_bp in it.
"""

from pathlib import Path

import yfinance as yf
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from stockatlas_api import api_bp

ROOT = Path(__file__).parent
app = Flask(__name__)
CORS(app)
app.register_blueprint(api_bp)


@app.route("/api/stocks", methods=["POST"])
def stocks():
    symbols = (request.get_json(silent=True) or {}).get("stocks", [])[:5]
    results = []
    for symbol in symbols:
        try:
            info = yf.Ticker(symbol).info
            results.append({
                "stock": symbol,
                "status": "success",
                "Current Price": info.get("currentPrice") or info.get("regularMarketPrice", "N/A"),
                "Market Cap": info.get("marketCap", "N/A"),
                "P/E": info.get("trailingPE", "N/A"),
                "EPS": info.get("trailingEps", "N/A"),
                "52 Week High": info.get("fiftyTwoWeekHigh", "N/A"),
                "52 Week Low": info.get("fiftyTwoWeekLow", "N/A"),
                "Volume": info.get("volume", "N/A"),
            })
        except Exception as error:
            results.append({"stock": symbol, "status": "error", "message": str(error)})
    return jsonify(results)


@app.route("/")
@app.route("/trading.html")
def trading():
    return send_from_directory(ROOT, "trading.html")


@app.route("/<page>.html")
def placeholder(page):
    return f"<p style='font-family:sans-serif'>Your existing {page}.html is served here.</p>"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
