# Binkd development roadmap

Updated 2026-12-26. Practice only; no real-money authorization.

| Build | Objective | Status |
|---|---|---|
| 001 | Genesis | Previously approved |
| 001.1 | Arcade gameplay | Previously approved |
| 001.2 | Market discovery | Previously approved; external discovery superseded |
| 001.3 | Live market reliability and practice settlement | In progress |
| 001.4 | Server-authoritative multiplayer | Locked |
| 002 | Advanced trading and authorized stock data | Locked |
| 003 | Binkd token and treasury architecture | Locked |
| 004 | Wallet, payments and buyback infrastructure | Locked |
| 005 | Security, economic validation, legal review and public launch | Locked |

## Current acceptance gates
- [x] V11.5 visual and core interaction baseline founder approved.
- [x] V12.2 dedicated token Coming Soon UI founder approved; SOL/BTC/ETH retained.
- [x] V12.3 mocked startup timeout, valid quote and interruption tests passed.
- [x] V12.4 total-return payout formula implemented and mocked ledger tests passed.
- [x] V12.5 direction-independent batch aggregation implemented; mocked mixed-cell, miss, duplicate, varied wager and batch reset tests passed.
- [x] V12.7 separate wager, gross return and net display; founder approved and reported extended gameplay, market switching and reconnect checks.
- [x] V12.8 research collector deployed separately; Kraken feed connected, Supabase schema and server-only credentials configured.
- [x] Initial persistent writes confirmed by Render logs: 87 and 90 observations (177 total); backend commit 9aecd91ccbbec357b664b4cc341bd1aec4e01baf.
- [ ] Independently read back stored batches; test retry deduplication, restart recovery and outage behavior.
- [ ] Enforce free-tier storage budget before extended collection; no silent deletion or paid upgrades.
- [ ] Validate quote freshness, missing intervals, sampling and frontend replay parity.
- [ ] Live 5/30/60-minute Safari sessions across SOL/BTC/ETH; market switching, reconnect, stale feeds, timing, accessibility and balance reconciliation.
- [ ] Verify sampling and interpolation settlement boundaries, gap handling, refund behavior and observed versus interpolated crossings.
- [ ] Recalibrate payout probabilities, correlated exposure and reserve requirements. 97% theoretical RTP / 3% house edge remains an unvalidated target.
- [ ] Founder acceptance of full 001.3 before multiplayer.

## Current payout specification
For each selected cell i, debit locked W_i. Hit indicator H_i is 1 for a hit, 0 for a miss. Gross payout R = sum(W_i × M_i × H_i). Net result = R minus sum(W_i), excluding separately refunded voids. Combined displayed multiplier = sum(M_i × H_i); with unequal wagers it is not a single effective return multiple. No additional stake return or repeated combo multiplication. Any row, column or diagonal qualifies. Active batch persists while it contains pending targets; next selection after resolution begins a new batch. Duplicate settlement forbidden. Existing cell multiplier schedule remains 0.25, 0.75, 1.5, 2, 3, 5; examples of other multipliers illustrate combined payouts, not a new cell schedule. Earlier same-row formula is superseded. V12.8 founder-approved replacement is probability-adjusted pricing: M = 0.97 / p, rounded down, with quotes rejected when M <= 1 or probability is unreliable. Lock accepted quotes; void invalid settlements. This is not yet deployed. Estimate probabilities on real data, validate on independent holdout and account for selection bias, correlation and uncertainty before release.

## Next execution order
1. Verify database readback and resilience; enforce storage budget.
2. Collect quality-controlled observations and document gaps (free hosting may sleep; no continuous-coverage guarantee).
3. Replay actual target windows, estimate probabilities and test on independent holdout.
4. Implement approved V12.8 pricing in practice preview, test settlement and exposure, preserve V12.7 visuals.
5. Complete founder acceptance of 001.3 before unlocking 001.4. No real-money release.

## Market and treasury direction
SOL, BTC and ETH use Kraken midpoint practice feeds. AAPL is simulated until authorized stock data is integrated. Binkd's own token replaces external memecoin discovery; Coming Soon until launch. Helius engine is experimental, server-only credentials, no continuous token subscription enabled. Preserve free infrastructure; future five-minute credit benchmark when token feed is ready, record before/after actual provider credits. No paid upgrades without approval.

Planned automated buybacks use realized house surplus after player liabilities and protected reserves. Token supply, ticker, allocation, treasury and launch remain unapproved. Independent settlement and conflict-of-interest safeguards required because house purchases can influence token prices. No guaranteed appreciation, no live buybacks, no real-money authorization. Legal review, data rights, security, solvency and responsible-use controls required before launch.

## Release discipline
Preserve approved visuals and gameplay unless founder authorizes change. Worker implements and tests; Manager reviews evidence; Head withholds release for unresolved defects. These are review perspectives. Development preview V12.7 deployed at commit ccff743630e6718f4cab5ad0ad6192826ce0f374. Main gameplay remains older; documentation synchronization does not promote code. Build first, verify second, announce third.
