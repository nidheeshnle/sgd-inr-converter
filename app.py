import time

import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

RATE_URL = "https://open.er-api.com/v6/latest/SGD"
FALLBACK_RATE = 65.0          # used only if the live API is unreachable
CACHE_SECONDS = 3600          # refresh the rate once an hour

_cache = {"rate": None, "fetched_at": 0, "source": "fallback"}


def get_rate():
    """Return (rate, source). Uses a cached live rate when possible."""
    now = time.time()
    if _cache["rate"] and now - _cache["fetched_at"] < CACHE_SECONDS:
        return _cache["rate"], _cache["source"]

    try:
        resp = requests.get(RATE_URL, timeout=5)
        resp.raise_for_status()
        rate = float(resp.json()["rates"]["INR"])
        _cache.update(rate=rate, fetched_at=now, source="live")
    except Exception:
        if _cache["rate"] is None:
            _cache.update(rate=FALLBACK_RATE, fetched_at=now, source="fallback")
    return _cache["rate"], _cache["source"]


PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SGD to INR Converter</title>
  <style>
    body { font-family: system-ui, sans-serif; background:#f4f6f8; display:flex;
           justify-content:center; padding:48px 16px; }
    .card { background:#fff; padding:28px; border-radius:12px; width:100%;
            max-width:380px; box-shadow:0 2px 12px rgba(0,0,0,.08); }
    h1 { font-size:1.3rem; margin-top:0; }
    input, button { width:100%; padding:12px; font-size:1rem; margin-top:12px;
                    box-sizing:border-box; border-radius:8px; border:1px solid #ccc; }
    button { background:#0b6cff; color:#fff; border:none; cursor:pointer; }
    #result { margin-top:20px; font-size:1.4rem; font-weight:600; }
    small { color:#666; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Singapore Dollar → Indian Rupee</h1>
    <input id="amount" type="number" min="0" step="any" placeholder="Amount in SGD" value="100">
    <button onclick="convert()">Convert</button>
    <div id="result"></div>
    <small id="meta"></small>
  </div>
  <script>
    async function convert() {
      const amount = document.getElementById('amount').value;
      const res = await fetch('/api/convert?amount=' + encodeURIComponent(amount));
      const data = await res.json();
      if (!res.ok) { document.getElementById('result').textContent = data.error; return; }
      document.getElementById('result').textContent =
        '₹ ' + data.inr.toLocaleString('en-IN', {maximumFractionDigits: 2});
      document.getElementById('meta').textContent =
        '1 SGD = ' + data.rate.toFixed(4) + ' INR (' + data.source + ' rate)';
    }
    convert();
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(PAGE)


@app.route("/api/convert")
def convert():
    try:
        amount = float(request.args.get("amount", ""))
        if amount < 0:
            raise ValueError
    except ValueError:
        return jsonify(error="Please provide a valid non-negative amount."), 400

    rate, source = get_rate()
    return jsonify(sgd=amount, inr=round(amount * rate, 2), rate=rate, source=source)


@app.route("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
