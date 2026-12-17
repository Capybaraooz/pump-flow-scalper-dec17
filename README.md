# Pump Flow Scalper (Dec 17)

[![make.fun · u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123/Capybaraooz/pump-flow-scalper-dec17/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123/Capybaraooz/pump-flow-scalper-dec17/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123)

Deterministic paper-trading bot for make.fun's pump.fun 6-hour replay,
ranked by net PnL. Paper money only; no real funds traded.

## Strategy

Most new bonding-curve coins fade. This bot only spends after the tape
confirms broad demand:

- **Entry** — within about 14 minutes of creation, at least 12 trades
  from at least 6 distinct buyers, buy flow at least 2.2x sell flow,
  price up 30%–140% from first seen, and 4–55 SOL of real quote
  reserves. Candidates rank by log price rise plus capped flow
  imbalance plus buyer diversity. Stake is 0.045 SOL.
- **Exits** — take profit at +40%, stop loss at -19%, a trailing exit
  14% below the peak once up 25%, or a roughly 22-minute time stop.
  Positions are always sold whole.
- **Guardrails** — tiny stakes against the bankroll, at most the
  harness position cap, and a relaxed late mode after about 2h50m
  secures at least twenty-eight distinct-coin round trips.
- **Determinism** — no clock, environment, or randomness; ties break
  by mint address, so both replay executions emit identical orders.

## Layout

- `main.py` — the bot (Python 3.13, standard library only)
- `vendor/makefun_bot.py` — the make.fun replay protocol shim from the kit
- `screenshot.png` — strategy summary card

Entry for: https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123
