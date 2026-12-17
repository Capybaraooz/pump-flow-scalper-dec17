"""Dec 17 entry: follow broad early demand, exit mechanically.

Idea in one breath: a newborn pump.fun coin earns a tiny paper
position only when many different wallets are already buying it,
the buy side dominates the sell side, and the curve price has
climbed enough to show momentum without going vertical.  Every
position is then managed by fixed percentage rules, so the bot
never argues with itself mid-trade.  A late, looser pass makes
sure enough distinct coins get traded for the round-trip guardrail.
All decisions derive from the replay tape alone.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot  # noqa: E402

LAMPORTS = makefun_bot.LAMPORTS_PER_SOL

# Position sizing: deliberately small versus the paper bankroll.
ORDER_LAMPORTS = 45_000_000
FLOOR_LAMPORTS = 20_000_000
BUY_BPS = 750
SELL_BPS = 950

# What "broad early demand" means numerically.
AGE_LIMIT = 2_100            # slots since first sight (~14 min)
TRADE_FLOOR = 12
BUYER_FLOOR = 6
RISE_BAND = (1.30, 2.40)     # versus the first price we saw
FLOW_MULTIPLE = 2.2          # buy lamports per sell lamport
RESERVE_BAND = (4, 55)       # real quote reserves, in SOL

# Mechanical exits, as multiples of the entry curve price.
PROFIT_AT = 1.40
LOSS_AT = 0.81
TRAIL_AFTER = 1.25
TRAIL_GAP = 0.86
HOLD_LIMIT = 3_450           # slots (~23 min) at most

# Late pass: trade more freely so the guardrail is met.
LATE_FROM = 25_500           # slots after the window opens
DISTINCT_GOAL = 28

# mint -> dict of running tape statistics
tape = {}
# mint -> [entry price, entry slot, best price since entry]
held = {}
ever_bought = set()
window_start = None


def spot(curve):
    """Curve price in quote-per-token, or None when unusable."""
    if curve is None or curve.virtual_token_reserves <= 0:
        return None
    return curve.virtual_quote_reserves / curve.virtual_token_reserves


def absorb(state, batch):
    """Fold one batch of tape events into the per-coin statistics."""
    for ev in batch["events"]:
        mint = ev["mint"]
        stats = tape.get(mint)
        if stats is None:
            stats = {
                "born": ev["slot"],
                "open": spot(state.curves.get(mint)),
                "trades": 0,
                "buyers": set(),
                "inflow": 0,
                "outflow": 0,
                "seen": ev["slot"],
            }
            tape[mint] = stats
        if stats["open"] is None:
            stats["open"] = spot(state.curves.get(mint))
        stats["seen"] = ev["slot"]
        if ev["event"] != "TradeEvent":
            continue
        stats["trades"] += 1
        lamports = int(ev.get("quote_amount") or ev.get("sol_amount") or 0)
        if ev.get("is_buy"):
            stats["inflow"] += lamports
            if ev.get("user"):
                stats["buyers"].add(ev["user"])
        else:
            stats["outflow"] += lamports


def sell_orders(state, batch, allowance):
    """Whole-position exits: profit, loss, trailing, or time."""
    out = []
    for mint in list(held):
        position = state.positions.get(mint)
        if position is None:
            if batch["slot"] - held[mint][1] > 200:
                held.pop(mint, None)
            continue
        entry_px, entry_slot, best_px = held[mint]
        now_px = spot(state.curves.get(mint))
        if now_px is None or not entry_px:
            continue
        best_px = max(best_px, now_px)
        held[mint] = [entry_px, entry_slot, best_px]
        move = now_px / entry_px
        stale = batch["slot"] - entry_slot >= HOLD_LIMIT
        rolled_over = best_px >= entry_px * TRAIL_AFTER and now_px <= best_px * TRAIL_GAP
        if move >= PROFIT_AT or move <= LOSS_AT or rolled_over or stale:
            if len(out) >= allowance:
                break
            out.append({
                "side": "sell",
                "mint": mint,
                "token_amount": position.token_amount,
                "max_slippage_bps": SELL_BPS,
            })
            held.pop(mint, None)
    return out


def wanted(stats, curve, price, slot, late):
    """True when a coin passes the demand filter (or the late pass)."""
    if curve is None or curve.complete or price is None:
        return False
    low_sol, high_sol = RESERVE_BAND
    if not low_sol * LAMPORTS <= curve.real_quote_reserves <= high_sol * LAMPORTS:
        return False
    if not stats["open"]:
        return False
    climb = price / stats["open"]
    if late:
        return stats["trades"] >= 4 and climb >= 0.78 and stats["inflow"] >= stats["outflow"]
    if slot - stats["born"] > AGE_LIMIT:
        return False
    if stats["trades"] < TRADE_FLOOR or len(stats["buyers"]) < BUYER_FLOOR:
        return False
    if not RISE_BAND[0] <= climb <= RISE_BAND[1]:
        return False
    return stats["inflow"] >= FLOW_MULTIPLE * max(stats["outflow"], 1)


def rank_key(stats, price):
    """Higher is better: climb, flow dominance, buyer breadth."""
    climb = price / stats["open"]
    dominance = stats["inflow"] / max(stats["outflow"], 1)
    breadth = min(len(stats["buyers"]), 24) / 24.0
    return math.log(climb) + 0.3 * math.log(min(dominance, 8.0)) + 0.2 * breadth


def forget_stale(slot):
    if len(tape) < 4_000:
        return
    for mint in [m for m, s in tape.items()
                 if slot - s["seen"] > AGE_LIMIT
                 and m not in held and m not in ever_bought]:
        tape.pop(mint, None)


def on_batch(state, batch):
    global window_start
    if window_start is None:
        window_start = batch["slot"]
    absorb(state, batch)
    forget_stale(batch["slot"])

    caps = state.hello["caps"]
    allowance = caps["max_orders_per_batch"]
    orders = sell_orders(state, batch, allowance)

    room = caps["max_open_positions"] - state.committed_position_count()
    cash = state.free_cash_lamports()
    fee = state.tx_fee_lamports()
    late = batch["slot"] - window_start >= LATE_FROM and len(ever_bought) < DISTINCT_GOAL

    shortlist = []
    for mint, stats in tape.items():
        if mint in ever_bought or mint in held or mint in state.positions:
            continue
        curve = state.curves.get(mint)
        price = spot(curve)
        if wanted(stats, curve, price, batch["slot"], late):
            shortlist.append((-rank_key(stats, price), mint, price))
    shortlist.sort()

    for _neg, mint, price in shortlist:
        if room <= 0 or len(orders) >= allowance:
            break
        spend = min(ORDER_LAMPORTS, state.max_buy_lamports(mint))
        if spend < FLOOR_LAMPORTS or cash < spend + fee:
            continue
        orders.append({
            "side": "buy",
            "mint": mint,
            "quote_lamports": spend,
            "max_slippage_bps": BUY_BPS,
        })
        held[mint] = [price, batch["slot"], price]
        ever_bought.add(mint)
        cash -= spend + fee
        room -= 1
    return orders


if __name__ == "__main__":
    makefun_bot.run(on_batch)
