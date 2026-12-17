# Broad-Demand Scalper — Dec 17

[![make.fun · u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123/Capybaraooz/pump-flow-scalper-dec17/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123/Capybaraooz/pump-flow-scalper-dec17/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123)

A deterministic bot for make.fun's six-hour pump.fun paper replay,
scored on net PnL.  Paper money only — nothing real is traded.

## How it trades

New coins mostly fade, so this bot waits for proof of demand:

- **Buy only broad demand.** Within roughly fourteen minutes of a
  coin appearing: twelve or more trades, six or more distinct
  buyers, buy flow at least 2.2 times sell flow, curve price up
  between 30% and 140% from first sight, and 4–55 SOL of real
  quote reserves.  Each order is a fixed 0.045 SOL.
- **Rank by breadth.** Candidates score on log price climb, capped
  flow dominance, and how many distinct wallets are buying — broad
  demand outranks a single whale.
- **Exit mechanically.** Sell the whole position at +40%, at −19%,
  on a 14% pullback from the peak after +25%, or after about
  twenty-three minutes, whichever comes first.
- **Meet the guardrail.** After roughly 2h50m a looser late pass
  keeps trading until at least twenty-eight distinct coins have
  been round-tripped.
- **Stay deterministic.** No clock, environment, or randomness is
  consulted; ties break by mint address, so repeated replay runs
  produce identical orders.

## Files

- `main.py` — the bot itself (Python 3.13, standard library only)
- `vendor/makefun_bot.py` — replay protocol shim shipped in the kit
- `screenshot.png` — one-card summary of the strategy

Bounty: https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-17-87d6f123
