#!/usr/bin/env python3
"""
Solana mainnet onchain snapshot — Sarahhh Builds proof-of-work sample #1.

Concept / sample work, built from zero as a public portfolio piece.
Not client work. No wallets, private keys, or paid APIs are used.

Fetches public Solana mainnet JSON-RPC data with the Python standard
library only, then writes:
  - data/snapshot-<YYYYMMDD-HHMMSS>.json   (dated raw + derived snapshot)
  - report.md                              (concise markdown mini-report)
  - index.html                             (self-contained dashboard)

Usage:
  python3 solana_snapshot.py
  python3 solana_snapshot.py --endpoint https://api.mainnet-beta.solana.com
"""

from __future__ import annotations

import argparse
import gzip
import html
import http.client
import json
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAMPORTS_PER_SOL = 1_000_000_000

DEFAULT_ENDPOINTS = [
    "https://api.mainnet-beta.solana.com",
    "https://solana-rpc.publicnode.com",
]

# (method, params) — all read-only, public mainnet RPC methods.
RPC_CALLS = [
    ("getHealth", []),
    ("getVersion", []),
    ("getSlot", [{"commitment": "finalized"}]),
    ("getBlockHeight", [{"commitment": "finalized"}]),
    ("getEpochInfo", [{"commitment": "finalized"}]),
    ("getRecentPerformanceSamples", [30]),
    ("getSupply", [{"commitment": "finalized"}]),
    ("getVoteAccounts", [{"commitment": "finalized"}]),
]


def saigon_tz():
    """Asia/Saigon is UTC+7 year-round (no DST). Prefer zoneinfo when the
    tz database is available; fall back to a fixed +07:00 offset."""
    try:
        from zoneinfo import ZoneInfo

        return ZoneInfo("Asia/Saigon")
    except Exception:
        return timezone(timedelta(hours=7), "Asia/Saigon")


def rpc_call(endpoint: str, method: str, params: list, timeout: float = 30.0):
    payload = json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    ).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "sarahhh-builds-sample/1.0",
            "Accept-Encoding": "gzip",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        body = json.loads(raw.decode("utf-8"))
    if "error" in body:
        raise RuntimeError(f"RPC error for {method}: {body['error']}")
    return body.get("result")


def fetch_all(endpoints: list[str]) -> tuple[dict, dict, list[str]]:
    """Try each endpoint per method; record graceful per-method errors."""
    results: dict = {}
    errors: dict = {}
    used: list[str] = []
    for method, params in RPC_CALLS:
        last_err = None
        for endpoint in endpoints:
            # Large responses (e.g. getVoteAccounts) can truncate on public
            # endpoints, so retry each endpoint a few times before falling back.
            for attempt in range(4):
                try:
                    results[method] = rpc_call(endpoint, method, params)
                    if endpoint not in used:
                        used.append(endpoint)
                    last_err = None
                    break
                except (
                    urllib.error.URLError,
                    TimeoutError,
                    RuntimeError,
                    ValueError,
                    OSError,
                    http.client.HTTPException,
                ) as exc:
                    last_err = f"{endpoint}: {exc}"
                    time.sleep(0.8 * (attempt + 1))
            if last_err is None:
                break
        if last_err is not None:
            errors[method] = last_err
            results[method] = None
    return results, errors, used


def derive(results: dict) -> dict:
    """Compute human-friendly derived metrics from raw RPC results."""
    d: dict = {}

    epoch = results.get("getEpochInfo") or {}
    if epoch:
        slots_in_epoch = epoch.get("slotsInEpoch") or 0
        slot_index = epoch.get("slotIndex") or 0
        d["epoch"] = epoch.get("epoch")
        d["slot_index"] = slot_index
        d["slots_in_epoch"] = slots_in_epoch
        d["epoch_progress_pct"] = (
            round(100.0 * slot_index / slots_in_epoch, 2) if slots_in_epoch else None
        )
        d["slots_remaining_in_epoch"] = slots_in_epoch - slot_index if slots_in_epoch else None
        d["transaction_count"] = epoch.get("transactionCount")

    samples = results.get("getRecentPerformanceSamples") or []
    tps_series, nonvote_series = [], []
    for s in samples:
        secs = s.get("samplePeriodSecs") or 0
        if secs:
            tps_series.append(round(s.get("numTransactions", 0) / secs, 1))
            nonvote_series.append(round(s.get("numNonVoteTransactions", 0) / secs, 1))
    # RPC returns newest first; reverse for chronological charting.
    d["tps_series_chronological"] = list(reversed(tps_series))
    d["nonvote_tps_series_chronological"] = list(reversed(nonvote_series))
    if tps_series:
        d["tps_latest"] = tps_series[0]
        d["tps_mean"] = round(statistics.mean(tps_series), 1)
        d["tps_median"] = round(statistics.median(tps_series), 1)
        d["tps_min"] = min(tps_series)
        d["tps_max"] = max(tps_series)
        d["nonvote_tps_latest"] = nonvote_series[0]
        d["nonvote_tps_mean"] = round(statistics.mean(nonvote_series), 1)
        d["perf_sample_count"] = len(tps_series)
        d["perf_sample_period_secs"] = samples[0].get("samplePeriodSecs")

    supply = (results.get("getSupply") or {}).get("value") or {}
    if supply:
        for key in ("total", "circulating", "nonCirculating"):
            if supply.get(key) is not None:
                d[f"supply_{key}_sol"] = round(supply[key] / LAMPORTS_PER_SOL, 2)
        if supply.get("total"):
            d["supply_circulating_pct"] = round(
                100.0 * supply.get("circulating", 0) / supply["total"], 2
            )

    votes = results.get("getVoteAccounts") or {}
    current = votes.get("current") or []
    delinquent = votes.get("delinquent") or []
    if current or delinquent:
        stakes = sorted(
            (v.get("activatedStake", 0) for v in current), reverse=True
        )
        total_stake = sum(stakes)
        d["validators_current"] = len(current)
        d["validators_delinquent"] = len(delinquent)
        d["activated_stake_sol"] = round(total_stake / LAMPORTS_PER_SOL, 2)
        if total_stake:
            for n in (1, 10, 20):
                d[f"top{n}_stake_share_pct"] = round(
                    100.0 * sum(stakes[:n]) / total_stake, 2
                )
        commissions = [v.get("commission") for v in current if v.get("commission") is not None]
        if commissions:
            d["commission_median_pct"] = statistics.median(commissions)
            d["commission_zero_count"] = sum(1 for c in commissions if c == 0)
        d["top_validators"] = [
            {
                "vote_pubkey": v.get("votePubkey"),
                "node_pubkey": v.get("nodePubkey"),
                "activated_stake_sol": round(v.get("activatedStake", 0) / LAMPORTS_PER_SOL, 2),
                "commission_pct": v.get("commission"),
                "last_vote": v.get("lastVote"),
            }
            for v in sorted(current, key=lambda v: v.get("activatedStake", 0), reverse=True)[:10]
        ]

    version = results.get("getVersion") or {}
    d["solana_core_version"] = version.get("solana-core")
    d["health"] = results.get("getHealth")
    d["slot_finalized"] = results.get("getSlot")
    d["block_height_finalized"] = results.get("getBlockHeight")
    if d["slot_finalized"] is not None and d["block_height_finalized"] is not None:
        d["skipped_slots_approx"] = d["slot_finalized"] - d["block_height_finalized"]
    return d


def fmt(n, suffix=""):
    if n is None:
        return "n/a"
    if isinstance(n, float):
        return f"{n:,.2f}{suffix}"
    return f"{n:,}{suffix}"


def build_report(snapshot: dict) -> str:
    d = snapshot["derived"]
    meta = snapshot["meta"]
    lines = [
        "# Solana Mainnet Onchain Mini-Report",
        "",
        "> **Sample / concept work** by **Sarahhh Builds** — a proof-of-work piece built",
        "> from zero for a public portfolio. Not client work, not financial advice.",
        "",
        f"- **Snapshot time:** {meta['fetched_at_saigon']} (Asia/Saigon) · {meta['fetched_at_utc']} (UTC)",
        f"- **Source:** public Solana mainnet JSON-RPC — {', '.join(meta['endpoints_used']) or 'n/a'}",
        "- **Commitment:** finalized (where applicable)",
        f"- **Health:** {d.get('health') or 'n/a'} · **Solana core:** {d.get('solana_core_version') or 'n/a'}",
        "",
        "## Headline numbers",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Finalized slot | {fmt(d.get('slot_finalized'))} |",
        f"| Finalized block height | {fmt(d.get('block_height_finalized'))} |",
        f"| Approx. skipped slots (slot − block height) | {fmt(d.get('skipped_slots_approx'))} |",
        f"| Epoch | {fmt(d.get('epoch'))} ({fmt(d.get('epoch_progress_pct'), '%')} through, "
        f"{fmt(d.get('slots_remaining_in_epoch'))} slots remaining) |",
        f"| Total transactions (epoch info) | {fmt(d.get('transaction_count'))} |",
        f"| Latest TPS | {fmt(d.get('tps_latest'))} |",
        f"| Mean TPS (last {d.get('perf_sample_count', 'n/a')} samples) | {fmt(d.get('tps_mean'))} |",
        f"| Median TPS | {fmt(d.get('tps_median'))} |",
        f"| TPS range | {fmt(d.get('tps_min'))} – {fmt(d.get('tps_max'))} |",
        f"| Latest non-vote TPS | {fmt(d.get('nonvote_tps_latest'))} |",
        f"| Mean non-vote TPS | {fmt(d.get('nonvote_tps_mean'))} |",
        f"| Total supply | {fmt(d.get('supply_total_sol'))} SOL |",
        f"| Circulating supply | {fmt(d.get('supply_circulating_sol'))} SOL "
        f"({fmt(d.get('supply_circulating_pct'), '%')}) |",
        f"| Non-circulating supply | {fmt(d.get('supply_nonCirculating_sol'))} SOL |",
        f"| Current validators | {fmt(d.get('validators_current'))} |",
        f"| Delinquent validators | {fmt(d.get('validators_delinquent'))} |",
        f"| Activated stake | {fmt(d.get('activated_stake_sol'))} SOL |",
        f"| Top 1 / 10 / 20 stake share | {fmt(d.get('top1_stake_share_pct'), '%')} / "
        f"{fmt(d.get('top10_stake_share_pct'), '%')} / {fmt(d.get('top20_stake_share_pct'), '%')} |",
        f"| Median validator commission | {fmt(d.get('commission_median_pct'), '%')} |",
        "",
        "## Reading the numbers",
        "",
        "- **TPS vs non-vote TPS:** in this snapshot the RPC returned identical",
        "  `numTransactions` and `numNonVoteTransactions` for every sample, so the two",
        "  series overlap exactly. Treat the figure as reported transaction throughput;",
        "  do not assume it separates validator votes from user activity.",
        "- **Skipped slots:** slot minus block height approximates slots that produced",
        "  no block over the chain's history — a rough liveness/quality signal, not a",
        "  per-validator score.",
        "- **Stake concentration:** top-10/top-20 share is a simple decentralization",
        "  gauge; it does not capture entity-level clustering (one operator, many nodes).",
        "",
        "## Top 10 validators by activated stake",
        "",
        "| # | Vote account | Stake (SOL) | Commission | Last vote |",
        "|---|---|---|---|---|",
    ]
    for i, v in enumerate(d.get("top_validators", []), 1):
        lines.append(
            f"| {i} | `{v['vote_pubkey']}` | {fmt(v['activated_stake_sol'])} | "
            f"{fmt(v['commission_pct'], '%')} | {fmt(v['last_vote'])} |"
        )
    if meta["errors"]:
        lines += ["", "## Fetch errors (graceful degradation)", ""]
        for method, err in meta["errors"].items():
            lines.append(f"- `{method}`: {err}")
    lines += [
        "",
        "## Method & limitations",
        "",
        "- Public RPC endpoints are rate-limited with no SLA; values are a point-in-time",
        "  snapshot and will differ on refresh.",
        "- Performance samples cover short windows (see snapshot JSON for period), so TPS",
        "  is indicative, not a benchmark.",
        "- Supply/validator figures reflect the RPC node's view at finalized commitment.",
        "- No price data is included; nothing here is investment advice.",
        "",
        "Refresh with: `python3 solana_snapshot.py`",
        "",
    ]
    return "\n".join(lines)


def build_dashboard(snapshot: dict) -> str:
    d = snapshot["derived"]
    meta = snapshot["meta"]
    data_json = json.dumps(
        {
            "tps": d.get("tps_series_chronological", []),
            "nonvote": d.get("nonvote_tps_series_chronological", []),
        }
    )
    top_rows = "\n".join(
        f"<tr><td>{i}</td><td class='mono'>{html.escape(str(v['vote_pubkey']))}</td>"
        f"<td class='num'>{fmt(v['activated_stake_sol'])}</td>"
        f"<td class='num'>{fmt(v['commission_pct'], '%')}</td></tr>"
        for i, v in enumerate(d.get("top_validators", []), 1)
    )
    cards = [
        ("Finalized slot", fmt(d.get("slot_finalized"))),
        ("Block height", fmt(d.get("block_height_finalized"))),
        ("Epoch", f"{fmt(d.get('epoch'))} · {fmt(d.get('epoch_progress_pct'), '%')}"),
        ("Latest TPS", fmt(d.get("tps_latest"))),
        ("Mean TPS", fmt(d.get("tps_mean"))),
        ("Non-vote TPS (latest)", fmt(d.get("nonvote_tps_latest"))),
        ("Circulating supply", f"{fmt(d.get('supply_circulating_sol'))} SOL"),
        ("Validators", f"{fmt(d.get('validators_current'))} current · {fmt(d.get('validators_delinquent'))} delinquent"),
        ("Activated stake", f"{fmt(d.get('activated_stake_sol'))} SOL"),
        ("Top-10 stake share", fmt(d.get("top10_stake_share_pct"), "%")),
    ]
    cards_html = "\n".join(
        f"<div class='card'><div class='label'>{html.escape(k)}</div>"
        f"<div class='value'>{html.escape(str(v))}</div></div>"
        for k, v in cards
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Solana Onchain Snapshot — Sarahhh Builds (Sample)</title>
<style>
  :root{{--bg:#0a1128;--panel:#111a3a;--panel2:#16224d;--mint:#3ef2c5;--violet:#8b7cf6;
        --text:#eef2ff;--muted:#9aa7d0;--border:#26336b}}
  *{{box-sizing:border-box}}
  body{{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
        background:radial-gradient(1000px 500px at 80% -10%,#2a1e5c 0%,var(--bg) 55%);color:var(--text)}}
  header,main,footer{{max-width:1100px;margin:0 auto;padding:24px 20px}}
  .badge{{display:inline-block;padding:4px 10px;border:1px solid var(--mint);color:var(--mint);
          border-radius:999px;font-size:12px;letter-spacing:.08em;text-transform:uppercase}}
  h1{{margin:14px 0 6px;font-size:clamp(26px,4vw,40px)}}
  h1 .grad{{background:linear-gradient(90deg,var(--mint),var(--violet));
            -webkit-background-clip:text;background-clip:text;color:transparent}}
  .sub{{color:var(--muted);margin:0}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:22px 0}}
  .card{{background:linear-gradient(160deg,var(--panel2),var(--panel));border:1px solid var(--border);
         border-radius:14px;padding:16px}}
  .label{{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.07em}}
  .value{{font-size:24px;font-weight:700;margin-top:6px;word-break:break-word}}
  .panel{{background:var(--panel);border:1px solid var(--border);border-radius:14px;
          padding:18px;margin:18px 0;overflow-x:auto}}
  .panel h2{{margin:0 0 4px;font-size:18px}}
  .panel p{{color:var(--muted);margin:0 0 12px;font-size:14px}}
  svg{{width:100%;height:auto;display:block}}
  table{{width:100%;border-collapse:collapse;font-size:14px}}
  th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--border)}}
  th{{color:var(--muted);font-weight:600}}
  .num{{text-align:right;font-variant-numeric:tabular-nums}}
  .mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;word-break:break-all}}
  .legend span{{display:inline-block;margin-right:18px;font-size:13px;color:var(--muted)}}
  .swatch{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}}
  footer{{color:var(--muted);font-size:13px}}
</style>
</head>
<body>
<header>
  <span class="badge">Sample / concept work</span>
  <h1>Solana Onchain Snapshot<br><span class="grad">Sarahhh Builds</span></h1>
  <p class="sub">Public mainnet RPC snapshot · {html.escape(meta['fetched_at_saigon'])} (Asia/Saigon) ·
     {html.escape(meta['fetched_at_utc'])} (UTC) · Health: {html.escape(str(d.get('health')))} ·
     Solana core {html.escape(str(d.get('solana_core_version')))}</p>
</header>
<main>
  <section class="grid">{cards_html}</section>

  <section class="panel">
    <h2>Transactions per second — recent performance samples</h2>
    <p>Each point is one RPC performance sample (oldest → newest). In this snapshot the RPC
       returned identical total and non-vote transaction counts, so the two lines overlap.</p>
    <div class="legend">
      <span><i class="swatch" style="background:#3ef2c5"></i>TPS</span>
      <span><i class="swatch" style="background:#8b7cf6"></i>Non-vote TPS</span>
    </div>
    <svg id="tpsChart" viewBox="0 0 960 340" role="img" aria-label="TPS line chart"></svg>
  </section>

  <section class="panel">
    <h2>Stake concentration</h2>
    <p>Share of activated stake held by the largest validators (current vote accounts).</p>
    <svg id="stakeChart" viewBox="0 0 960 220" role="img" aria-label="Stake concentration bar chart"></svg>
  </section>

  <section class="panel">
    <h2>Top 10 validators by activated stake</h2>
    <p>Vote account, stake and commission at snapshot time.</p>
    <table>
      <thead><tr><th>#</th><th>Vote account</th><th class="num">Stake (SOL)</th><th class="num">Commission</th></tr></thead>
      <tbody>{top_rows}</tbody>
    </table>
  </section>
</main>
<footer>
  Built from zero as proof-of-work sample #1 by Sarahhh Builds. Not client work and not
  financial advice. Data: public Solana mainnet JSON-RPC ({html.escape(', '.join(meta['endpoints_used']))}).
  Refresh with <span class="mono">python3 solana_snapshot.py</span>.
</footer>
<script>
const DATA = {data_json};
const STAKE = [
  {{label:"Top 1", value:{d.get('top1_stake_share_pct') or 0}}},
  {{label:"Top 10", value:{d.get('top10_stake_share_pct') or 0}}},
  {{label:"Top 20", value:{d.get('top20_stake_share_pct') or 0}}}
];
function lineChart(svg, series) {{
  const W=960,H=340,P={{l:56,r:16,t:16,b:36}};
  const all=series.flatMap(s=>s.values);
  if(!all.length){{svg.innerHTML='<text x="20" y="40" fill="#9aa7d0">No performance samples returned.</text>';return;}}
  const max=Math.max(...all)*1.1, min=0;
  const x=i=>P.l+(W-P.l-P.r)*(series[0].values.length<2?0:i/(series[0].values.length-1));
  const y=v=>H-P.b-(H-P.t-P.b)*((v-min)/(max-min||1));
  let out='';
  for(let g=0;g<=4;g++){{const v=min+(max-min)*g/4, yy=y(v);
    out+=`<line x1="${{P.l}}" y1="${{yy}}" x2="${{W-P.r}}" y2="${{yy}}" stroke="#26336b" stroke-width="1"/>`
        +`<text x="${{P.l-8}}" y="${{yy+4}}" fill="#9aa7d0" font-size="12" text-anchor="end">${{Math.round(v).toLocaleString()}}</text>`;}}
  for(const s of series){{
    const pts=s.values.map((v,i)=>x(i)+','+y(v)).join(' ');
    out+=`<polyline points="${{pts}}" fill="none" stroke="${{s.color}}" stroke-width="2.5" stroke-linejoin="round"/>`;
    s.values.forEach((v,i)=>{{out+=`<circle cx="${{x(i)}}" cy="${{y(v)}}" r="3" fill="${{s.color}}"><title>${{s.name}}: ${{v}}</title></circle>`;}});
  }}
  out+=`<text x="${{P.l}}" y="${{H-10}}" fill="#9aa7d0" font-size="12">oldest sample</text>`
      +`<text x="${{W-P.r}}" y="${{H-10}}" fill="#9aa7d0" font-size="12" text-anchor="end">newest sample</text>`;
  svg.innerHTML=out;
}}
function barChart(svg, bars) {{
  const W=960,H=220,P={{l:56,r:16,t:16,b:36}};
  const max=Math.max(...bars.map(b=>b.value),1)*1.15;
  const bw=(W-P.l-P.r)/bars.length;
  let out='';
  bars.forEach((b,i)=>{{
    const h=(H-P.t-P.b)*(b.value/max), x=P.l+i*bw+bw*0.22, y=H-P.b-h;
    out+=`<rect x="${{x}}" y="${{y}}" width="${{bw*0.56}}" height="${{h}}" rx="6" fill="${{i%2?'#8b7cf6':'#3ef2c5'}}"><title>${{b.label}}: ${{b.value}}%</title></rect>`
        +`<text x="${{x+bw*0.28}}" y="${{y-8}}" fill="#eef2ff" font-size="15" font-weight="700" text-anchor="middle">${{b.value}}%</text>`
        +`<text x="${{x+bw*0.28}}" y="${{H-12}}" fill="#9aa7d0" font-size="13" text-anchor="middle">${{b.label}}</text>`;
  }});
  svg.innerHTML=out;
}}
lineChart(document.getElementById('tpsChart'),[
  {{name:'TPS',color:'#3ef2c5',values:DATA.tps}},
  {{name:'Non-vote TPS',color:'#8b7cf6',values:DATA.nonvote}}
]);
barChart(document.getElementById('stakeChart'),STAKE);
</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--endpoint",
        action="append",
        dest="endpoints",
        help="RPC endpoint (repeatable). Defaults to public mainnet endpoints.",
    )
    args = parser.parse_args()
    endpoints = args.endpoints or DEFAULT_ENDPOINTS

    now_utc = datetime.now(timezone.utc)
    now_saigon = now_utc.astimezone(saigon_tz())

    results, errors, used = fetch_all(endpoints)
    if all(v is None for v in results.values()):
        print("All RPC calls failed:", json.dumps(errors, indent=2), file=sys.stderr)
        return 1

    snapshot = {
        "meta": {
            "sample": "Sarahhh Builds proof-of-work #1 — concept/sample work, not client work",
            "fetched_at_utc": now_utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "fetched_at_saigon": now_saigon.strftime("%Y-%m-%d %H:%M:%S"),
            "endpoints_tried": endpoints,
            "endpoints_used": used,
            "errors": errors,
        },
        "derived": derive(results),
        "raw": results,
    }

    data_dir = HERE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    stamp = now_saigon.strftime("%Y%m%d-%H%M%S")
    snapshot_path = data_dir / f"snapshot-{stamp}.json"
    snapshot_path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    (HERE / "report.md").write_text(build_report(snapshot), encoding="utf-8")
    (HERE / "index.html").write_text(build_dashboard(snapshot), encoding="utf-8")

    d = snapshot["derived"]
    print(f"Snapshot: {snapshot_path}")
    print(f"Report:   {HERE / 'report.md'}")
    print(f"Dashboard:{HERE / 'index.html'}")
    print(
        "Slot {slot} · Epoch {epoch} · Latest TPS {tps} · Validators {vals}".format(
            slot=d.get("slot_finalized"),
            epoch=d.get("epoch"),
            tps=d.get("tps_latest"),
            vals=d.get("validators_current"),
        )
    )
    if errors:
        print(f"Warnings (partial data): {errors}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
