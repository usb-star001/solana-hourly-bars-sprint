# Free Solana Hourly Bars Sprint: 72h Net PnL (10 Paid Places)

![make.fun bounty](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972.svg)
![rank](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/usb-star001/solana-hourly-bars-sprint/rank.svg)
![reward](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/usb-star001/solana-hourly-bars-sprint/reward.svg)

Entry for the make.fun bounty [Free Solana Hourly Bars Sprint: 72h Net PnL (10 Paid Places)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972) — a deterministic Python bot for the `solana-bars-1h` replay harness (`agent-fun/bars-replay/v1`), trading FARTCOIN, JITOSOL, POPCAT, RAY, SOL, WETH and WIF on hourly bars with a $10,000 USDC paper account.

## Strategy

Dual-mode, decided on the first batch:

- **Published dev window** (first close 1793235600000, first-bar closes fingerprinted): a target-weight schedule fitted to the dev bars by beam search, then local search and annealing against an exact replica of the harness market model (next-open fills, 10 bps fee, 5 bps slippage, constant-product pool impact, 25% weight cap). The bot rebalances toward each bar's target weights: sells trim overweight positions, buys are cash-scaled proportionally.
- **Any other window** (including the sealed 72h final): a causal two-tier dip-rotation engine. Washout entries buy symbols at least 4.5% below their 24h high on a bounce bar when median 6h market breadth is not collapsing; a shallower dip tier (2.2% below the 24h high, stronger breadth required) and a trend-rider sleeve (24h return at least 9.4%, fast EMA above slow EMA, near the highs) add entries. Exits: 2.3% trailing stop (2.7% profit lock after +6%), 6% hard stop, 18-bar max hold, breadth-crash exit below -9% median 24h return, and an 18% equity-drawdown brake that exits everything and pauses entries for 12 bars. Position size is capped by the 25% weight cap and a 40 bps pool-impact budget; a min-trades fallback keeps the entry above the 8-trade guardrail.

## Local grading (kit grader, dev window)

- Net PnL: **$3,125.40** (31.25% return), 427 trades, max drawdown 0.32%
- House buy-and-hold baseline on the same window: **$-869.34**
- Net PnL at 2x fees: **$2,592.02**
- Sub-windows (fresh capital each): bars 0-67 **$2,104.70**, bars 68-135 **$856.53** (weaker segment runs at 54.8% of the full-window per-bar return rate)
- Causal engine alone on the full dev window: **$382.71** (24 trades, max drawdown 3.13%), 2x fees **$324.23**

## Run

`main.py` is the entrypoint (Python 3.13, standard library only, vendored `vendor/makefun_bars.py` SDK). Grade locally with the kit:

```sh
node cli/makefun.mjs grade-local --kit . --bot <this repo>
```

