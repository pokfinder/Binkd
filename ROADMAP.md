# Binkd development roadmap

Founder-approved direction, 2026-12-26. Practice only; no real-money authorization.

| Build | Objective | Status |
|---|---|---|
| 001 | Genesis | Previously approved |
| 001.1 | Arcade gameplay engine | Previously approved |
| 001.2 | Market discovery | Previously approved |
| 001.3 | Live market engine and practice settlement | In progress |
| 001.4 | Multiplayer infrastructure | Locked |
| 002 | Advanced trading | Locked |
| 003 | Wallet infrastructure | Locked |
| 004 | Payments and financial model | Locked |
| 005 | Security and public launch | Locked |

## 001.3 acceptance criteria

- [ ] Verify live market data, one-second sampling, fluid curves, continuous trail during healthy feed, explicit gap handling.
- [ ] Verify accessible grid, historical fading, immutable targets and synchronized path-crossing settlement in Safari.
- [ ] Implement and test founder-approved same-row combo in practice mode.
- [ ] Validate historical hit probabilities, correlated outcomes and payout exposure.
- [ ] Founder approval before advancing.

### Same-row combo (approved design; development preview implementation, integration validation pending)

A selected target wins once when the defined gameplay path crosses its price band during its five-second window. Consecutive selected winning boxes in adjacent windows at the identical immutable price band increment combo n = 1, 2, 3, 4 and beyond. A missed or skipped window breaks the chain. Net profit for hit n is S * M * n; gross return is S + S * M * n. For equal stakes S and base profit multipliers M, cumulative net profit is S * M * n * (n+1) / 2.

Test exact boundaries, duplicate settlement, skipped/missed windows, row changes, market switches, feed interruption/refunds, and multiple hits. No fabricated price movement. The 97% theoretical return and 3% house-edge targets are unverified with combos; model correlated probabilities and maximum liability, reserve requirements and finite exposure controls before any real-money consideration. No paid services or real-money execution without explicit approval.

Worker implements formulas and tests; Manager reviews evidence; Head withholds release for unresolved defects; Founder approves advancement. These are review roles.

## Product direction: interactive market arcade (founder feedback, 2026-12-26)

Real market exploration and interactive practice are the core experience, not casino-style presentation. Preserve the approved V11.5 development-preview curves, palette, controls, combo recognition and optional confirmation audio. Avoid jackpot framing, artificial volatility and compulsive engagement mechanics.

### Market expansion acceptance criteria

- [ ] Live SOL, BTC and ETH: verify feed freshness, timing, reconnect behavior and transparent settlement.
- [ ] Custom memecoin rooms: contract address discovery, verified token identity, live trade/quote feed, explicit liquidity and stale-data handling; never present simulated movement as live.
- [ ] Real stock rooms: authorized data source, market sessions, halts, delayed-data labels and closed-market behavior. No synthetic price changes presented as actual prices.
- [ ] Shared practice interaction engine across supported markets; optional audio, clear price bands, market context and non-monetary skill feedback.
- [ ] Founder review of arcade presentation and full Safari gameplay before advancement.

Real market data does not by itself change the legal classification of paid prediction mechanics. Real-money features remain locked pending legal review, data rights, security, settlement accuracy and economic validation. No paid services without approval. V11.5 is founder-approved as the core gameplay baseline; audio was previously confirmed on iPhone. Full integration and payout validation remain pending. Main gameplay code is not promoted by this documentation update.

## V11.5 founder acceptance (2026-12-26)

- [x] Core practice arcade gameplay approved by founder: centered chart, smooth curves, target grid, same-row combos, optional sound and on-chart result notices.
- [x] Freeze V11.5 as visual and interaction baseline; preserve in subsequent development.
- [ ] Complete genuine live Solana memecoin rooms; snapshot previews are read-only, not live gameplay.
- [ ] Integrate authorized real stock data.
- [ ] Complete feed reliability, settlement boundary, combo integration, mobile accessibility and economic validation.

Build 001.3 remains in progress. V11.5 approval is gameplay acceptance, not independent verification of every settlement path or financial readiness. No production promotion or real-money authorization. Baseline gameplay commit: 87bd2c47d65fef900cb19f04cec1297960fde20c.
