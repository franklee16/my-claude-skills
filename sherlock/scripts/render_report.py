"""Render a self-contained HTML profile report from Sherlock results.

Reads results.json (from run_checks.py) and verified.json (the identity
judgments), and writes one HTML file with no external assets, fonts, or
scripts. Everything is inline, so the file works offline and can be emailed
or archived as-is.

Usage:
    python render_report.py --results osint/jane-doe/results.json \\
        --verified osint/jane-doe/verified.json --out osint/jane-doe/report.html
"""

import argparse
import html
import json
import os
import sys
import time

VERDICTS = ["confirmed", "likely", "rejected", "unverified"]

VERDICT_LABEL = {
    "confirmed": "Confirmed",
    "likely": "Likely",
    "rejected": "Rejected",
    "unverified": "Unverified",
}

CSS = """
:root {
  --bg: #fbfbfa; --panel: #ffffff; --ink: #1c1b19; --muted: #6b6862;
  --line: #e3e1dc; --accent: #2f6f4f; --warn: #8a6d1f; --bad: #9a3b32;
  --good-bg: #eaf3ee; --warn-bg: #f7f1de; --bad-bg: #f8eceb; --muted-bg: #f2f1ee;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #16171a; --panel: #1e2024; --ink: #e8e6e1; --muted: #9b978f;
    --line: #2e3136; --accent: #74c096; --warn: #d9b661; --bad: #e08a80;
    --good-bg: #1c2b23; --warn-bg: #2b2619; --bad-bg: #2e1f1e; --muted-bg: #24262a;
  }
}
* { box-sizing: border-box; }
body {
  margin: 0; padding: 40px 24px 80px; background: var(--bg); color: var(--ink);
  font: 15px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}
.wrap { max-width: 940px; margin: 0 auto; }
h1 { font-size: 26px; margin: 0 0 6px; letter-spacing: -0.01em; }
h2 { font-size: 17px; margin: 40px 0 12px; letter-spacing: -0.01em; }
h3 { font-size: 14px; margin: 24px 0 8px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; }
.sub { color: var(--muted); font-size: 13px; margin-bottom: 28px; }
.panel { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 18px 20px; }
.meta { display: grid; grid-template-columns: 150px 1fr; gap: 6px 16px; font-size: 14px; }
.meta dt { color: var(--muted); }
.meta dd { margin: 0; }
.copy { user-select: all; }
.stats { display: flex; flex-wrap: wrap; gap: 10px; margin: 18px 0 4px; }
.stat { border: 1px solid var(--line); border-radius: 6px; padding: 10px 14px; background: var(--panel); min-width: 104px; }
.stat .n { font-size: 20px; font-weight: 600; font-variant-numeric: tabular-nums; }
.stat .l { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; margin-top: 2px; }
.tag { display: inline-block; font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 20px; vertical-align: 1px; }
.t-confirmed { background: var(--good-bg); color: var(--accent); }
.t-likely { background: var(--warn-bg); color: var(--warn); }
.t-rejected { background: var(--bad-bg); color: var(--bad); }
.t-unverified { background: var(--muted-bg); color: var(--muted); }
.item { border: 1px solid var(--line); border-radius: 8px; background: var(--panel); padding: 14px 16px; margin-bottom: 10px; }
.item .head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px; }
.item .site { font-weight: 600; }
.item .handle { color: var(--muted); font-size: 13px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
.item a { color: var(--accent); text-decoration: none; word-break: break-all; }
.item a:hover { text-decoration: underline; }
.item .note { margin: 8px 0 0; font-size: 13.5px; color: var(--muted); }
.item .evid { margin: 8px 0 0; font-size: 13px; }
.item .evid b { font-weight: 600; }
.item .evid span { color: var(--muted); }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }
th { color: var(--muted); font-weight: 600; font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; }
tr:last-child td { border-bottom: none; }
td.url { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; word-break: break-all; }
details { margin-top: 10px; }
summary { cursor: pointer; font-size: 13px; color: var(--muted); }
pre { background: var(--muted-bg); border: 1px solid var(--line); border-radius: 6px; padding: 12px; overflow-x: auto; font-size: 12px; }
pre, .copy { white-space: pre-wrap; word-break: break-word; }
footer { margin-top: 48px; padding-top: 16px; border-top: 1px solid var(--line); color: var(--muted); font-size: 12px; }
@media print {
  body { padding: 0; background: #fff; }
  .panel, .item, .stat { break-inside: avoid; }
}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
<div class="wrap">
<h1>{title}</h1>
<div class="sub">{subtitle}</div>

<div class="panel">
<dl class="meta">
{meta}
</dl>
</div>

<div class="stats">{stats}</div>

<h2>Accounts</h2>
{body}

<h2>Method</h2>
<div class="panel">
{method}
</div>

<details>
<summary>Full check log ({row_count} rows)</summary>
<p>Every site checked against every handle, with the status the CLI reported.</p>
{table}
</details>

<details>
<summary>JSON export</summary>
<pre>{json_export}</pre>
</details>

<footer>
Generated {generated} by the Sherlock skill. Public profile URLs only; no account was logged into or accessed.
</footer>
</div>
</body>
</html>
"""


def esc(value):
    return html.escape(str(value if value is not None else ""))


def load_json(path, required=True):
    if not path:
        if required:
            raise SystemExit("A required JSON file was not supplied.")
        return None
    if not os.path.exists(path):
        if required:
            raise SystemExit(f"File not found: {path}")
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def build_items(candidates, verdicts, profiles):
    """Join candidates, verdicts and fetched profile text into report items."""
    verdict_map = {}
    for entry in verdicts.get("verified", []) if verdicts else []:
        url = (entry.get("url_user") or "").strip()
        if url:
            verdict_map[url] = entry

    profile_map = {}
    for prof in (profiles or {}).get("profiles", []):
        url = (prof.get("url_user") or "").strip()
        if url:
            profile_map[url] = prof

    items = []
    for cand in candidates:
        url = cand.get("url_user", "")
        entry = verdict_map.get(url)
        verdict = (entry or {}).get("verdict", "unverified")
        if verdict not in VERDICTS:
            verdict = "unverified"
        note = (entry or {}).get("note", "")
        prof = profile_map.get(url, {})
        items.append(
            {
                "site": cand.get("name", ""),
                "handle": cand.get("username", ""),
                "url": url,
                "verdict": verdict,
                "note": note,
                "title": prof.get("title", ""),
                "description": prof.get("meta_description", ""),
                "text": prof.get("text", ""),
                "error": prof.get("error", ""),
                "http_status": cand.get("http_status", ""),
            }
    )
    return items


def render_card(item):
    """Render one judged profile as a card with its evidence."""
    out = ['<div class="item">']
    out.append('<div class="head">')
    out.append(f'<span class="site">{esc(item["site"])}</span>')
    out.append(f'<span class="handle">@{esc(item["handle"])}</span>')
    out.append(
        f'<span class="tag t-{item["verdict"]}">{VERDICT_LABEL[item["verdict"]]}</span>'
    )
    out.append("</div>")
    if item["url"]:
        out.append(
            f'<div class="copy"><a href="{esc(item["url"])}">{esc(item["url"])}</a></div>'
        )
    if item["note"]:
        out.append(f'<p class="note">{esc(item["note"])}</p>')
    evidence = []
    if item["title"]:
        evidence.append(f"<b>Page title:</b> {esc(item['title'])}")
    if item["description"]:
        evidence.append(f"<b>Meta:</b> {esc(item['description'])}")
    if item["error"]:
        evidence.append(f"<b>Fetch:</b> {esc(item['error'])}")
    if evidence:
        out.append('<p class="evid">' + "<br>".join(evidence) + "</p>")
    snippet = item["text"][:400]
    if snippet:
        out.append(
            "<details><summary>Page text excerpt</summary>"
            f'<pre class="copy">{esc(snippet)}</pre></details>'
        )
    out.append("</div>")
    return "\n".join(out)


def render_unverified(items):
    """Render unverified candidates as a compact table.

    There are often 60+ of these. Full cards would bury the accounts that
    actually matter, so the table lists them without per-item prose.
    """
    if not items:
        return ""
    parts = [
        f"<h3>{VERDICT_LABEL['unverified']} ({len(items)})</h3>",
        "<p class=\"note\">Candidates the search returned but that were not confirmed as the "
        "subject's. Listed for completeness; most are handle collisions on other people's "
        "accounts.</p>",
        "<table><thead><tr><th>Site</th><th>Handle</th><th>Page title</th><th>URL</th></tr></thead><tbody>",
    ]
    for item in items:
        title = item["title"] or (item["error"] or "")
        parts.append(
            "<tr>"
            f"<td>{esc(item['site'])}</td>"
            f"<td>{esc(item['handle'])}</td>"
            f"<td>{esc(title[:90])}</td>"
            f'<td class="url">{esc(item["url"])}</td>'
            "</tr>"
        )
    parts.append("</tbody></table>")
    return "\n".join(parts)


def render_items(items):
    """Group items by verdict: cards for judged ones, a table for the rest."""
    out = []
    for verdict in ("confirmed", "likely", "rejected"):
        group = [i for i in items if i["verdict"] == verdict]
        if not group:
            continue
        out.append(f"<h3>{VERDICT_LABEL[verdict]} ({len(group)})</h3>")
        for item in group:
            out.append(render_card(item))
    out.append(render_unverified([i for i in items if i["verdict"] == "unverified"]))
    if not out:
        out.append("<p>No candidate profiles were checked.</p>")
    return "\n".join(out)


def render_table(rows):
    """Render the full per-site status table."""
    if not rows:
        return "<p>No rows.</p>"
    parts = [
        "<table><thead><tr><th>Handle</th><th>Site</th><th>Status</th><th>HTTP</th><th>URL</th></tr></thead><tbody>"
    ]
    for row in rows:
        parts.append(
            "<tr>"
            f"<td>{esc(row.get('username', ''))}</td>"
            f"<td>{esc(row.get('name', ''))}</td>"
            f"<td>{esc(row.get('exists', ''))}</td>"
            f"<td>{esc(row.get('http_status', ''))}</td>"
            f'<td class="url">{esc(row.get("url_user", ""))}</td>'
            "</tr>"
        )
    parts.append("</tbody></table>")
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", required=True, help="results.json from run_checks.py")
    ap.add_argument("--verified", help="verified.json with identity judgments")
    ap.add_argument("--profiles", help="profiles.json from fetch_profiles.py")
    ap.add_argument("--out", required=True, help="output HTML path")
    ap.add_argument("--subject", help="subject name for the report title")
    ap.add_argument("--brief", help="one-line description of the subject")
    args = ap.parse_args()

    results = load_json(args.results)
    # A path supplied on the command line must exist; an omitted one is fine.
    verdicts = load_json(args.verified, required=args.verified is not None) or {}
    profiles = load_json(args.profiles, required=args.profiles is not None)

    summary = results.get("summary", {})
    by_status = summary.get("by_status", {})
    rows = results.get("rows", [])

    # The CLI expands a {?} handle into several concrete ones, so the list in
    # results.json may hold the pattern rather than what was actually queried.
    handles = results.get("handles", [])
    queried = []
    for row in rows:
        name = row.get("username", "")
        if name and name not in queried:
            queried.append(name)
    if queried:
        handles = queried

    candidates = results.get("candidates")
    if candidates is None:
        candidates = [
            r
            for r in rows
            if r.get("exists") in ("Claimed", "WAF") and r.get("url_user")
        ]
    items = build_items(candidates, verdicts, profiles)

    # Verdicts are keyed on the exact url_user string. A mismatch — a trailing
    # slash, a www. prefix — drops the judgment silently, so report it.
    candidate_urls = {c.get("url_user", "") for c in candidates}
    unmatched = [
        e.get("url_user", "")
        for e in verdicts.get("verified", [])
        if e.get("url_user") not in candidate_urls
    ]
    if unmatched:
        print(
            f"Warning: {len(unmatched)} verdict(s) did not match any candidate URL "
            "and were ignored:",
            file=sys.stderr,
        )
        for url in unmatched[:10]:
            print(f"  {url}", file=sys.stderr)
        print(
            "  Keys must match url_user in results.json character for character.",
            file=sys.stderr,
        )

    counts = {v: 0 for v in VERDICTS}
    for item in items:
        counts[item["verdict"]] += 1

    title = args.subject or "Account profile"
    generated = time.strftime("%Y-%m-%d %H:%M")
    subtitle = args.brief or "Accounts located across the Sherlock site list"

    sites_per_handle = {}
    for row in rows:
        sites_per_handle.setdefault(row.get("username", ""), set()).add(
            row.get("name", "")
        )
    max_sites = max((len(v) for v in sites_per_handle.values()), default=0)

    meta_rows = [
        ("Subject", args.subject or "—"),
        ("Brief", args.brief or "—"),
        ("Handles checked", ", ".join(f"@{h}" for h in handles) or "—"),
        ("Sites/handle", str(max_sites) if max_sites else "—"),
        ("Rows checked", str(summary.get("total_rows", len(rows)))),
        ("Generated", generated),
    ]
    meta = "\n".join(
        f"<dt>{esc(k)}</dt><dd class=\"copy\">{esc(v)}</dd>" for k, v in meta_rows
    )

    stat_values = [
        (counts["confirmed"], "Confirmed"),
        (counts["likely"], "Likely"),
        (counts["unverified"], "Unverified"),
        (counts["rejected"], "Rejected"),
        (by_status.get("Claimed", 0), "URLs claimed"),
        (by_status.get("WAF", 0), "Blocked by WAF"),
    ]
    stats = "\n".join(
        f'<div class="stat"><div class="n">{n}</div><div class="l">{esc(lbl)}</div></div>'
        for n, lbl in stat_values
    )

    method_lines = [
        "Handles were checked against the Sherlock site list "
        "(<a href=\"https://github.com/sherlock-project/sherlock\">sherlock-project/sherlock</a>), "
        "which queries public profile URLs directly.",
        "",
        "A URL that responded is not proof of identity. Every candidate was fetched and matched "
        "against the brief on display name, bio, location, employer and linked domains. "
        "Confirmed means the profile content matches the subject; rejected means it does not; "
        "unverified means the page could not be read or the evidence was inconclusive.",
        "",
        "Statuses from the search phase: "
        + ", ".join(
            f"{k} {v}" for k, v in sorted(by_status.items()) if v
        )
        + ".",
    ]
    if by_status.get("Unknown"):
        method_lines.append(
            f"{by_status['Unknown']} site(s) returned an error or timed out and were not "
            "re-checked, so a handle may exist there without appearing in this report."
        )

    export = {
        "subject": args.subject,
        "brief": args.brief,
        "generated": generated,
        "handles": handles,
        "handle_patterns": results.get("handles", []),
        "status_counts": by_status,
        "verdicts": {k: counts[k] for k in VERDICTS},
        "accounts": [
            {
                "site": i["site"],
                "handle": i["handle"],
                "url": i["url"],
                "verdict": i["verdict"],
                "note": i["note"],
            }
            for i in items
        ],
    }

    page = TEMPLATE.format(
        title=esc(title),
        subtitle=esc(subtitle),
        css=CSS,
        meta=meta,
        stats=stats,
        body=render_items(items),
        method="\n".join(f"<p>{esc(line)}</p>" if line else "" for line in method_lines),
        table=render_table(rows),
        row_count=len(rows),
        json_export=esc(json.dumps(export, indent=2, ensure_ascii=False)),
        generated=esc(generated),
    )

    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(page)

    print(f"Verified: {counts['confirmed']} confirmed, {counts['likely']} likely, "
          f"{counts['unverified']} unverified, {counts['rejected']} rejected")
    print(f"Wrote {out_path} ({os.path.getsize(out_path):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
