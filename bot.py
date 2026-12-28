"""Live paper bot for predicted-predictions-week-01 (kookimmy-predictions).

Thesis: outside a few outlier leaders, the paid-place bar in this race is
tiny (rank 25 MPPM ~0.16). MPPM(gamma=10) rewards steady small gains, so
the bot buys a diversified basket of heavy favourites (implied price
0.85-0.97) in small size, never chases long shots, and cuts any contract
whose price collapses through 0.60. Binary contracts settle at 0 or 1;
a favourite basket earns the carry when most resolve YES, and the cut
rule caps the damage when one flips.

Orders are tagged mf1.<commit8>.<n>. Paper only, no real money.
"""

import json
import os
import time
import urllib.request

API = "https://api.predicted.gg"
COMMIT8 = os.environ.get("COMMIT8", "00000000")
FAVOURITE_MIN = 0.85     # only buy contracts the market prices as likely
FAVOURITE_MAX = 0.97     # above this the carry is too thin for the risk
COLLAPSE_CUT = 0.60      # exit if a held contract falls through here
MAX_PER_CONTRACT_USD = 1500
MAX_POSITIONS = 12
POLL_SECONDS = 1800
_counter = 0


def key() -> str:
    path = os.path.expanduser(
        "~/workspace/tools/predicted/.env.kookimmy-predictions")
    for line in open(path):
        if line.startswith("CT_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("CT_API_KEY not found")


def call(method: str, route: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(
        API + route, method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {key()}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def tag() -> str:
    global _counter
    _counter += 1
    return f"mf1.{COMMIT8}.{_counter}"


def instruments() -> list[dict]:
    data = call("GET", "/v1/instruments?asset_class=prediction&limit=200")
    return data.get("items", data.get("instruments", []))


def positions() -> dict:
    data = call("GET", "/v1/positions")
    return {p["symbol"]: p for p in data.get("items", [])}


def order(symbol: str, side: str, qty: float) -> dict:
    return call("POST", "/v1/orders", {
        "client_order_id": tag(), "symbol": symbol,
        "asset_class": "prediction", "side": side,
        "qty": f"{qty:.2f}", "type": "market", "time_in_force": "gtc"})


def rebalance() -> list[str]:
    actions = []
    held = positions()
    for symbol, pos in held.items():
        mark = float(pos.get("mark_price") or 0)
        if 0 < mark < COLLAPSE_CUT:
            order(symbol, "sell", float(pos["qty"]))
            actions.append(f"cut {symbol} at {mark:.2f}")
    held = positions()
    if len(held) >= MAX_POSITIONS:
        return actions
    for inst in instruments():
        symbol = inst.get("symbol")
        price = inst.get("last_price") or inst.get("mark_price")
        if not symbol or symbol in held or price is None:
            continue
        price = float(price)
        if FAVOURITE_MIN <= price <= FAVOURITE_MAX:
            qty = MAX_PER_CONTRACT_USD / price
            order(symbol, "buy", qty)
            actions.append(f"buy favourite {symbol} at {price:.2f}")
            held[symbol] = {}
            if len(held) >= MAX_POSITIONS:
                break
    return actions


if __name__ == "__main__":
    while True:
        try:
            print(time.strftime("%H:%M:%S"), rebalance(), flush=True)
        except Exception as exc:
            print("error", exc, flush=True)
        time.sleep(POLL_SECONDS)
