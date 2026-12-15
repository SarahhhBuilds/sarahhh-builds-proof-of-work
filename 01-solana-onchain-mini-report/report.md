# Solana Mainnet Onchain Mini-Report

> **Sample / concept work** by **Sarahhh Builds** — a proof-of-work piece built
> from zero for a public portfolio. Not client work, not financial advice.

- **Snapshot time:** 2026-12-15 15:30:46 (Asia/Saigon) · 2026-12-15 08:30:46 UTC (UTC)
- **Source:** public Solana mainnet JSON-RPC — https://api.mainnet-beta.solana.com
- **Commitment:** finalized (where applicable)
- **Health:** ok · **Solana core:** 4.5.0-rc.1

## Headline numbers

| Metric | Value |
|---|---|
| Finalized slot | 481,741,719 |
| Finalized block height | 459,744,500 |
| Approx. skipped slots (slot − block height) | 21,997,219 |
| Epoch | 1,115 (14.29% through, 370,276 slots remaining) |
| Total transactions (epoch info) | 571,277,332,402 |
| Latest TPS | 1,231.80 |
| Mean TPS (last 30 samples) | 1,256.10 |
| Median TPS | 1,239.20 |
| TPS range | 1,052.50 – 1,703.40 |
| Latest non-vote TPS | 1,231.80 |
| Mean non-vote TPS | 1,256.10 |
| Total supply | 639,314,882.96 SOL |
| Circulating supply | 595,541,589.74 SOL (93.15%) |
| Non-circulating supply | 43,773,293.22 SOL |
| Current validators | 636 |
| Delinquent validators | 46 |
| Activated stake | 413,947,528.33 SOL |
| Top 1 / 10 / 20 stake share | 3.98% / 25.08% / 35.75% |
| Median validator commission | 5.00% |

## Reading the numbers

- **TPS vs non-vote TPS:** in this snapshot the RPC returned identical
  `numTransactions` and `numNonVoteTransactions` for every sample, so the two
  series overlap exactly. Treat the figure as reported transaction throughput;
  do not assume it separates validator votes from user activity.
- **Skipped slots:** slot minus block height approximates slots that produced
  no block over the chain's history — a rough liveness/quality signal, not a
  per-validator score.
- **Stake concentration:** top-10/top-20 share is a simple decentralization
  gauge; it does not capture entity-level clustering (one operator, many nodes).

## Top 10 validators by activated stake

| # | Vote account | Stake (SOL) | Commission | Last vote |
|---|---|---|---|---|
| 1 | `CcaHc2L43ZWjwCHART3oZoJvHLAe9hzT2DJNUpBzoTN1` | 16,495,181.54 | 7% | 481,741,819 |
| 2 | `he1iusunGwqrNtafDtLdhsUQDFvo13z9sUa36PauBtk` | 16,378,457.32 | 0% | 481,741,819 |
| 3 | `3N7s9zXMZ4QqvHQR15t5GNHyqc89KduzMP7423eWiD5g` | 11,161,810.84 | 0% | 481,741,819 |
| 4 | `51JBzSTU5rAM8gLAVQKgp4WoZerQcSqWC7BitBzgUNAm` | 10,337,340.46 | 10% | 481,741,819 |
| 5 | `8GbwASqdpw4dVcwbWUxbHXMrjyQx2aKkoBR5H1GJF8iD` | 9,973,180.87 | 0% | 481,741,819 |
| 6 | `26pV97Ce83ZQ6Kz9XT4td8tdoUFPTng8Fb8gPyc53dJx` | 9,154,687.31 | 7% | 481,741,819 |
| 7 | `CatzoSMUkTRidT5DwBxAC2pEtnwMBTpkCepHkFgZDiqb` | 8,879,307.30 | 5% | 481,741,819 |
| 8 | `9QU2QSxhb24FUX3Tu2FpczXjpK3VYrvRudywSZaM29mF` | 8,071,576.95 | 7% | 481,741,819 |
| 9 | `DumiCKHVqoCQKD8roLApzR5Fit8qGV5fVQsJV9sTZk4a` | 6,919,730.00 | 0% | 481,741,819 |
| 10 | `DdCNGDpP7qMgoAy6paFzhhak2EeyCZcgjH7ak5u5v28m` | 6,454,111.84 | 5% | 481,741,819 |

## Method & limitations

- Public RPC endpoints are rate-limited with no SLA; values are a point-in-time
  snapshot and will differ on refresh.
- Performance samples cover short windows (see snapshot JSON for period), so TPS
  is indicative, not a benchmark.
- Supply/validator figures reflect the RPC node's view at finalized commitment.
- No price data is included; nothing here is investment advice.

Refresh with: `python3 solana_snapshot.py`
