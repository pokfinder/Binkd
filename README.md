# binkd.

any market. any move.

Independent browser market arcade and directional practice simulator. Practice points only; no real funds.

## Current status (2026-12-26)
Development preview: 001.3v.12.5, deployed commit 1435321917ecd2961deb9fb26e749a9bc4122442.
- [Development preview](https://binkd-dev-preview.onrender.com/?v=001.3v.12.5)
- [Main sandbox](https://binkd-sandbox.onrender.com): older gameplay baseline, not promoted.
- SOL, BTC and ETH use Kraken public best-bid/ask midpoint data, with interpolated practice paths and approximately two seconds display buffering. Interpolated points are not observed trades.
- AAPL remains explicitly simulated. Real stock data is planned.
- Dedicated Binkd token market is Coming Soon; external memecoin discovery is retired in the preview. No token launched or buybacks enabled.

## Practice mechanics
Each selected five-second target deducts its locked wager W. A hit returns W × M, where M is the locked cell multiplier; a miss returns zero. No extra stake return. All winning cells in an active selection batch contribute to the additive displayed multiplier, independent of row or column. Actual payout is the sum of individual winning payouts. A new batch starts when no prior targets remain pending. See [roadmap](ROADMAP.md) for verification gates.

## Approved design
No bow. Red #E60032, pink #FF69B4, white #FFFFFF, yellow #FFDF66, blue #A7DAFA, black #252525, soft pink #FFE3ED, blush #FFF5F8, candy #FFB6C1. Original artwork, centered chart, compact grid, light/dark modes, optional audio. Preserve approved interface.

## Development
Serve index.html with a static HTTP server. The experimental Python market engine is separate, with server-only Helius credentials; never commit secrets. Continuous token streaming is not enabled. No paid services or real transactions without founder approval. Worker, Manager and Head review roles and founder acceptance required before advancement.
