---
name: sherlock
description: Find a person's accounts across ~400 websites by driving the real Sherlock CLI (sherlock-project/sherlock), then verify which profiles actually belong to them and write a self-contained HTML report. Use when the user asks to find someone's social media or online accounts, search a username across sites, check their own digital footprint, do OSINT on a person, or mentions Sherlock.
license: MIT
---

# Sherlock: find a person's accounts

Finds a person's accounts across the Sherlock site list from a free-form brief, verifies which
hits really belong to that person, and writes an HTML report.

**The real Sherlock CLI does the searching.** Do not reimplement site detection, do not hand-roll
HTTP probes, do not maintain your own site list. `scripts/run_checks.py` shells out to the installed
`sherlock` binary and parses its CSV. Everything in `scripts/` is glue around that CLI.

Workflow: **brief → variants → check → verify → report**. Steps 1, 2 and 4 are gates: present the
result and stop until the user answers.

## Conventions

- `<SKILL_DIR>` — the folder containing this `SKILL.md`. Scripts live in `<SKILL_DIR>/scripts`.
- `<OUT>` — output folder, default `osint/<slug>` under the current working directory. `<slug>` is
  a short ASCII name for the subject (`osint/jane-doe`).
- `<PY>` — a working Python 3.10+ interpreter. On Windows `python` is often a Microsoft Store stub
  that exists on PATH but only prints an install prompt, so run each candidate instead of checking
  that it resolves.

```bash
PY=""; OLD=""
for c in python3 python "py -3"; do
  if $c -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then PY="$c"; break; fi
  [ -z "$OLD" ] && v=$($c -c 'import platform; print(platform.python_version())' 2>/dev/null) && OLD="$c = Python $v"
done
[ -n "$PY" ] && echo "$PY" || echo "No Python 3.10+ found${OLD:+ (found: $OLD)}"
```

The line printed is `<PY>`. If nothing qualifies, say so and offer to install Python
(`winget install -e --id Python.Python.3.12` on Windows, `brew install python` on macOS,
`apt-get install -y python3` on Debian). Do not install without the user's go-ahead.

Scripts in `<SKILL_DIR>/scripts` use the standard library only. No pip installs.

On Windows, prefix the command with `PYTHONUTF8=1` if the console is cp1252 — otherwise printing
a non-ASCII page title raises `UnicodeEncodeError`:

```bash
PYTHONUTF8=1 <PY> "<SKILL_DIR>/scripts/..."
```

The scripts also reconfigure their own stdout to UTF-8, so this is a belt-and-braces note for
cases where the interpreter's locale differs.

## 1. Brief (gate)

Sort the user's description into:

- **names** — native script and any spellings given
- **known usernames** — handles the user already knows
- **platforms** — where the user has already seen them
- **context** — city, job, school, age, photo, employer

If the brief is thin, run a quick web search for the name and each known handle first and collect
extra handles and facts. Then write back what you will assume versus what the user stated, ask the
questions that matter (one at a time — "Is the Jane Doe at CityU the one you're after?"), and
stop until they confirm.

## 2. Variants (gate)

Generate username candidates by reasoning. Rules and per-platform conventions:
`references/variants.md`.

Rank by likelihood — known handles first, then mechanical variants, then speculative ones. Present
the top ~15 in a table with a one-line rationale each, and stop until the user approves.

Two things to tell the user up front:

- Each variant is checked against ~400 sites. At roughly 80 seconds per variant of wall clock, the
  approved list drives the runtime.
- The CLI accepts the `{?}` wildcard, which expands to three variants at once (`_`, `-`, `.`).
  `scripts/run_checks.py` passes it through. Use it for handles where only the separator is
  uncertain, but expand the rest yourself so each result is attributable to one handle.

Write the approved list to `<OUT>/usernames.txt`, one handle per line, no `@`.

Handles must be usable as filenames — the CLI names its CSV `{username}.csv`, so a handle
containing `/ : * ? " < > | \` or a reserved Windows name (`CON`, `NUL`, `COM1`…) crashes the CLI
partway through a run. `run_checks.py` detects those and skips them with a reason rather than
letting them take down the batch, but the handle should not be dropped silently either — tell the
user which one was skipped and why.

## 3. Check

```bash
<PY> "<SKILL_DIR>/scripts/run_checks.py" --usernames "<OUT>/usernames.txt" --out "<OUT>" --jobs 4
```

The script shards the handle list across parallel `sherlock` processes, then merges every
per-handle CSV into `<OUT>/results.csv` and `<OUT>/results.json`.

Useful flags:

- `--site GitHub --site Reddit` — limit to named sites. Also overrides the upstream exclusion and
  NSFW filters for those sites.
- `--nsfw` — include adult sites. Only when the user asks.
- `--proxy http://host:port` — route requests, site list included, through a proxy.
- `--timeout 20` — per-request timeout in seconds (default 20, the CLI's own default is 60).
- `--jobs N` — parallel CLI processes (default 4).
- `--local` — use the site list bundled inside the CLI instead of fetching the live manifest.
- `--sherlock-cmd` — path to the binary, if it is not on PATH.

A full run over ~400 sites takes about 80 seconds per handle. Run it in the background and report
the ETA rather than waiting silently:

```bash
<PY> "<SKILL_DIR>/scripts/run_checks.py" --usernames "<OUT>/usernames.txt" --out "<OUT>" --jobs 4 > "<OUT>/check.log" 2>&1
```

Progress is on stdout and per-chunk detail lands in `<OUT>/logs/`. `results.json` holds the merged
results plus a `summary` block with per-status counts.

Statuses, and what each one means for the report:

| Status | Meaning | Action |
|---|---|---|
| `Claimed` | profile URL responded as existing | verify — see step 4 |
| `Available` | no profile at that URL | report as not found |
| `WAF` | bot protection blocked the request | verify — the handle may exist behind the wall |
| `Unknown` | connection failed or timed out | ignore, or retry if the site matters |
| `Illegal` | handle format not allowed on that site | ignore |

`Claimed` means a URL responded, not that the profile belongs to your subject. Many sites return
HTTP 200 for any path, and Sherlock's own status codes are sometimes wrong (a `Claimed` row with
HTTP 403 is a false positive). Step 4 is what separates a real account from a collision.

## 4. Verify (gate)

Fetch each `Claimed` and `WAF` profile URL:

```bash
<PY> "<SKILL_DIR>/scripts/fetch_profiles.py" --results "<OUT>/results.json" --out "<OUT>/profiles.json"
```

The script fetches the pages in parallel and strips them to text, recording the final URL, page
title, meta description and a text excerpt for each. A full sweep produces 60–100 candidate
profiles, so rank them before reading them:

```bash
<PY> "<SKILL_DIR>/scripts/match_signals.py" --profiles "<OUT>/profiles.json" --name "Full Name" --context "City" "Employer" --show 15
```

This scores each profile against the brief's name and context terms — full name as a phrase,
individual name parts, and context terms — weighted toward the page title and meta description
over body text. It prints a ranked shortlist with the evidence behind each score.

Read the shortlist, then open the pages behind the top scores to make the call. The score
separates candidates; it does not decide them. A profile that merely repeats the handle in its
title (`torvalds's profile on AudioJungle`) scores low but is not disproven — read it before
rejecting.

Verdict rules and the signals worth checking: `references/verify.md`.

Write your judgments to `<OUT>/verified.json`:

```json
{
  "verified": [
    {"url_user": "https://github.com/janedoe", "verdict": "confirmed", "note": "bio names Jane Doe, CityU email domain in README"},
    {"url_user": "https://x.com/jane", "verdict": "rejected", "note": "different person, posts about marine biology"},
    {"url_user": "https://www.reddit.com/user/jdoe", "verdict": "unverified", "note": "page blocked, could not read"}
  ]
}
```

`verdict` is `confirmed`, `likely`, `rejected` or `unverified`. Key on `url_user` exactly as it
appears in `results.json`. Any `Claimed` URL you do not list is treated as `unverified`.

Then show the user the split — confirmed, likely, rejected, unverified — and stop. Do not proceed to
the report until they confirm the classification.

## 5. Report

```bash
<PY> "<SKILL_DIR>/scripts/render_report.py" --results "<OUT>/results.json" --verified "<OUT>/verified.json" --out "<OUT>/report.html"
```

Self-contained HTML: no external CSS, no fonts, no scripts, no network calls when opened. Copyable
fields, a JSON export block, and the full per-site status table so the reader can see what was
checked and what was not.

The report states the subject, the brief, the handles checked, the verification method, and the
timestamp. If the bulk check was skipped or stopped early, say so in the report body.

## Rules

- **Lawful use only.** The user checks their own footprint, does due diligence, or researches a
  legitimate subject with a reason. This tool is for that, not for stalking, harassment, or
  building a dossier on a private individual. If the request reads as the latter, say so once and
  decline; do not soften it into a footnote.
- **Do not fabricate.** Every row in the report traces to a checked URL. A handle nobody verified
  stays `unverified` in the report rather than being quietly promoted.
- **Public data only.** Sherlock queries public profile URLs. Nothing here logs into anything.
- **Rate limits.** The default 4 parallel jobs is polite. Raise it only if the user asks.
