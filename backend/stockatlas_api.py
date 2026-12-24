"""
StockAtlas dashboard API extension.

Adds two read-only endpoints used by the redesigned trading.html dashboard,
without touching your existing /api/stocks route:

    POST /api/history   -> historical closes, daily % change and currency per stock
    GET  /api/fx        -> live FX rates from Yahoo Finance for currency conversion

Register it in your existing app.py with two lines:

    from stockatlas_api import api_bp
    app.register_blueprint(api_bp)
"""

import math
import re

import yfinance as yf
from flask import Blueprint, jsonify, request

api_bp = Blueprint("stockatlas_api", __name__)

PERIOD_INTERVALS = {
    "1mo": "1d",
    "3mo": "1d",
    "6mo": "1d",
    "1y": "1d",
    "5y": "1wk",
}
MAX_STOCKS = 5
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9.\-&^=]{1,20}$")
CURRENCY_PATTERN = re.compile(r"^[A-Za-z]{3}$")


def _clean_float(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(number) or math.isinf(number) else number


def _normalise_symbols(raw):
    if not isinstance(raw, list):
        return None
    symbols = []
    for item in raw:
        if not isinstance(item, str):
            return None
        symbol = item.strip().upper()
        if not SYMBOL_PATTERN.match(symbol):
            return None
        if symbol not in symbols:
            symbols.append(symbol)
    if not 1 <= len(symbols) <= MAX_STOCKS:
        return None
    return symbols


def _currency_of(ticker):
    try:
        currency = ticker.fast_info["currency"]
    except Exception:
        currency = None
    return currency or "USD"


@api_bp.route("/api/history", methods=["POST"])
def history():
    payload = request.get_json(silent=True) or {}
    symbols = _normalise_symbols(payload.get("stocks"))
    period = payload.get("period", "1y")

    if symbols is None:
        return jsonify({"error": f"Provide 1-{MAX_STOCKS} valid ticker symbols."}), 400
    if period not in PERIOD_INTERVALS:
        return jsonify({"error": "Unsupported period."}), 400

    results = []
    for symbol in symbols:
        try:
            ticker = yf.Ticker(symbol)
            frame = ticker.history(period=period, interval=PERIOD_INTERVALS[period])
            closes = frame["Close"].dropna() if not frame.empty else []

            if len(closes) == 0:
                results.append({"stock": symbol, "status": "error", "message": "No price history found."})
                continue

            recent = ticker.history(period="5d", interval="1d")["Close"].dropna()
            last_close = _clean_float(recent.iloc[-1]) if len(recent) else None
            prev_close = _clean_float(recent.iloc[-2]) if len(recent) > 1 else None
            change_pct = (
                (last_close - prev_close) / prev_close * 100
                if last_close is not None and prev_close
                else None
            )

            results.append({
                "stock": symbol,
                "status": "success",
                "currency": _currency_of(ticker),
                "dates": [index.strftime("%Y-%m-%d") for index in closes.index],
                "closes": [round(float(value), 4) for value in closes.values],
                "previousClose": prev_close,
                "lastClose": last_close,
                "changePercent": _clean_float(change_pct),
            })
        except Exception as error:  # Yahoo occasionally fails for a single symbol
            results.append({"stock": symbol, "status": "error", "message": str(error)})

    return jsonify(results)


@api_bp.route("/api/fx", methods=["GET"])
def fx_rates():
    target = request.args.get("to", "USD").strip().upper()
    sources = [code.strip() for code in request.args.get("from", "").split(",") if code.strip()]

    if not CURRENCY_PATTERN.match(target) or len(sources) > 10:
        return jsonify({"error": "Invalid currency request."}), 400

    rates = {}
    for source in sources:
        if not CURRENCY_PATTERN.match(source):
            return jsonify({"error": "Invalid currency code."}), 400

        # LSE and some other venues quote in pence (GBp) or cents (ZAc, ILA).
        minor_unit = source in ("GBp", "ZAc", "ILA")
        base = {"GBp": "GBP", "ZAc": "ZAR", "ILA": "ILS"}.get(source, source.upper())
        divisor = 100 if minor_unit else 1

        if base == target:
            rates[source] = 1 / divisor
            continue
        try:
            closes = yf.Ticker(f"{base}{target}=X").history(period="5d")["Close"].dropna()
            rate = _clean_float(closes.iloc[-1]) if len(closes) else None
            rates[source] = rate / divisor if rate else None
        except Exception:
            rates[source] = None

    return jsonify({"to": target, "rates": rates})
