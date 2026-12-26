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

### Same-row combo (approved design, not implemented)

A selected target wins once when the defined gameplay path crosses its price band during its five-second window. Consecutive selected winning boxes in adjacent windows at the identical immutable price band increment combo n = 1, 2, 3, 4 and beyond. A missed or skipped window breaks the chain. Net profit for hit n is S * M * n; gross return is S + S * M * n. For equal stakes S and base profit multipliers M, cumulative net profit is S * M * n * (n+1) / 2.

Test exact boundaries, duplicate settlement, skipped/missed windows, row changes, market switches, feed interruption/refunds, and multiple hits. No fabricated price movement. The 97% theoretical return and 3% house-edge targets are unverified with combos; model correlated probabilities and maximum liability, reserve requirements and finite exposure controls before any real-money consideration. No paid services or real-money execution without explicit approval.

Worker implements formulas and tests; Manager reviews evidence; Head withholds release for unresolved defects; Founder approves advancement. These are review roles.
