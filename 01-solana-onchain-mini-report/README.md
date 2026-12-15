# Solana Onchain Mini-Report + Dashboard

**Proof-of-work sample #1 by Sarahhh Builds** — programming + data/research.

> **Sample / concept work disclosure:** This is a self-initiated portfolio piece,
> built from zero to demonstrate skills. It is **not client work**, was not
> commissioned by anyone, and is not financial or investment advice. Nothing in
> this folder has been published or submitted anywhere; it is prepared for
> review first.

## What this is

A small, reproducible pipeline that pulls **public Solana mainnet** data from
JSON-RPC and turns it into three artifacts:

| File | What it is |
|---|---|
| `solana_snapshot.py` | Runnable fetcher + report/dashboard generator (Python 3, **standard library only**) |
| `data/snapshot-<YYYYMMDD-HHMMSS>.json` | Dated snapshot: metadata, derived metrics, and the full raw RPC responses |
| `report.md` | Concise markdown mini-report generated from the latest snapshot |
| `index.html` | Self-contained static dashboard (no CDN, no external assets) with KPI cards, a TPS line chart, and a stake-concentration bar chart drawn as inline SVG from embedded snapshot data |

The dashboard uses the Sarahhh Builds identity: dark navy background, mint and
violet accents, geometric styling, no portrait imagery.

## Data sources

Public Solana mainnet JSON-RPC, read-only methods only — no wallets, private
keys, seed phrases, or paid APIs:

- Primary endpoint: `https://api.mainnet-beta.solana.com`
- Fallback endpoint: `https://solana-rpc.publicnode.com`
- Methods: `getHealth`, `getVersion`, `getSlot`, `getBlockHeight`,
  `getEpochInfo`, `getRecentPerformanceSamples` (30 samples),
  `getSupply`, `getVoteAccounts` — at `finalized` commitment where applicable.

Derived metrics include epoch progress, TPS statistics (latest / mean / median /
range), circulating-supply share, validator counts, activated stake, top-1/10/20
stake concentration, median commission, and approximate skipped slots
(slot − block height).

## How to run / refresh

```bash
cd 01-solana-onchain-mini-report
python3 solana_snapshot.py
```

That fetches fresh data, writes a new dated JSON snapshot under `data/`, and
regenerates `report.md` and `index.html` from it. Open `index.html` in any
browser — it works offline once generated.

Optional: use a different endpoint (repeatable; tried in order):

```bash
python3 solana_snapshot.py --endpoint https://api.mainnet-beta.solana.com
```

## Method notes

- **Graceful degradation:** each RPC method is retried per endpoint and then
  falls back to the next endpoint. If a method still fails, the error is
  recorded in the snapshot metadata and shown in the report instead of
  crashing the run. The script only exits non-zero if *every* call fails.
- **Large responses:** `getVoteAccounts` returns a big payload that public
  endpoints sometimes truncate mid-stream. The fetcher requests gzip encoding
  and retries, which resolved the truncation observed while building this
  sample.
- **Timestamps:** every snapshot is stamped in both Asia/Saigon and UTC.
  Asia/Saigon is UTC+7 year-round; the script uses `zoneinfo` when available
  and falls back to a fixed +07:00 offset.
- **TPS vs non-vote TPS:** in the bundled snapshot the RPC returned identical
  `numTransactions` and `numNonVoteTransactions` for all 30 samples, so the two
  dashboard lines overlap exactly. The report flags this rather than assuming
  the headline figure separates validator votes from user activity.

## Limitations

- Public RPC endpoints are rate-limited and have no SLA; heavy or historical
  queries would need a dedicated RPC or indexer.
- This is a point-in-time snapshot. Slot, TPS, supply, and validator figures
  change constantly and will differ on refresh.
- Performance samples cover short windows (60s each in the bundled snapshot),
  so TPS is indicative, not a benchmark.
- Stake concentration is measured per vote account; it does not detect
  entity-level clustering (one operator running many validators).
- No price, token, or wallet-level data is included.

## Skills demonstrated

- Python scripting with zero dependencies (HTTP, JSON, statistics, file I/O)
- Working with a public blockchain JSON-RPC API, including retries/fallbacks
- Data cleaning and derived-metric design
- Turning raw onchain data into a readable report and a responsive,
  dependency-free HTML/SVG dashboard
