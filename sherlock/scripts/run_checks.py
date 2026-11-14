"""Drive the Sherlock CLI across a list of usernames and merge its CSV output.

This is a thin wrapper: the Sherlock CLI (https://github.com/sherlock-project/sherlock)
does all site detection. This script only shards the handle list across parallel CLI
processes, captures their output, and merges the per-handle CSVs into one result set.

Usage:
    python run_checks.py --usernames handles.txt --out osint/jane-doe
"""

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

CSV_FIELDS = [
    "username",
    "name",
    "url_main",
    "url_user",
    "exists",
    "http_status",
    "response_time_s",
]

STATUS_ORDER = ["Claimed", "Available", "WAF", "Unknown", "Illegal"]

# The CLI names its CSV file {username}.csv, so a handle containing any of
# these makes the CLI crash with FileNotFoundError when it tries to write it —
# aborting the chunk and losing every handle queued after it.
INVALID_FILENAME_CHARS = '<>:"/\\|?*'
RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}
MAX_FILENAME_STEM = 200


def username_problem(handle):
    """Return why a handle cannot be checked, or None if it is safe.

    The CLI derives its CSV filename directly from the handle, so handles that
    are not usable as filenames are rejected here rather than crashing the run.
    """
    if not handle:
        return "empty"
    bad = [c for c in INVALID_FILENAME_CHARS if c in handle]
    if bad:
        return f"contains {''.join(bad)}, which cannot appear in a filename"
    if handle != handle.rstrip(" ."):
        return "ends with a space or period, which Windows strips"
    if handle.split(".")[0].upper() in RESERVED_NAMES:
        return "is a reserved Windows device name"
    if len(handle) > MAX_FILENAME_STEM:
        return f"is {len(handle)} characters, too long for a filename"
    return None


def resolve_sherlock(explicit):
    """Locate the Sherlock CLI. Returns the command as a list."""
    if explicit:
        return [explicit]
    found = shutil.which("sherlock")
    if found:
        return [found]
    # Fall back to the installed package, which ships an entry point.
    try:
        import sherlock_project  # noqa: F401

        return [sys.executable, "-m", "sherlock_project"]
    except ImportError:
        raise SystemExit(
            "Sherlock CLI not found. Install it with:\n"
            "  pip install sherlock-project\n"
            "Or pass --sherlock-cmd /path/to/sherlock"
        )


def read_usernames(path):
    """Read handles from a file, one per line, ignoring blanks and # comments."""
    handles = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#"):
                handles.append(line)
    if not handles:
        raise SystemExit(f"No usernames found in {path}")
    return handles


def shard(items, n):
    """Split items into at most n near-equal chunks, preserving order."""
    n = max(1, min(n, len(items)))
    size, extra = divmod(len(items), n)
    chunks, start = [], 0
    for i in range(n):
        end = start + size + (1 if i < extra else 0)
        chunks.append(items[start:end])
        start = end
    return [c for c in chunks if c]


def run_chunk(chunk, chunk_dir, args, cmd):
    """Run one Sherlock invocation over a chunk of handles."""
    os.makedirs(chunk_dir, exist_ok=True)
    log_path = os.path.join(chunk_dir, "sherlock.log")

    # --print-all is required: without it the CLI writes only Claimed rows to
    # its CSV, and the report needs the full per-site status table.
    argv = list(cmd) + [
        "--csv",
        "--print-all",
        "--no-color",
        "--timeout",
        str(args.timeout),
        "--folderoutput",
        chunk_dir,
    ]
    if args.site:
        for site in args.site:
            argv += ["--site", site]
    if args.nsfw:
        argv.append("--nsfw")
    if args.proxy:
        argv += ["--proxy", args.proxy]
    if args.local:
        argv.append("--local")
    if args.ignore_exclusions:
        argv.append("--ignore-exclusions")
    argv += chunk

    started = time.time()
    with open(log_path, "w", encoding="utf-8") as log:
        log.write("$ " + " ".join(argv) + "\n\n")
        log.flush()
        try:
            proc = subprocess.run(
                argv,
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=args.max_seconds,
            )
            code = proc.returncode
            timed_out = False
        except subprocess.TimeoutExpired:
            code = None
            timed_out = True
            log.write(f"\n*** timed out after {args.max_seconds}s ***\n")

    elapsed = time.time() - started
    return {
        "chunk": chunk,
        "dir": chunk_dir,
        "log": log_path,
        "returncode": code,
        "timed_out": timed_out,
        "elapsed_s": round(elapsed, 1),
    }


def collect_rows(chunk_dir):
    """Read every per-handle CSV in a chunk directory into a list of dicts."""
    rows = []
    for name in sorted(os.listdir(chunk_dir)):
        if not name.endswith(".csv"):
            continue
        path = os.path.join(chunk_dir, name)
        with open(path, encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                rows.append({k: row.get(k, "") for k in CSV_FIELDS})
    return rows


def summarize(rows):
    """Per-status counts overall and per handle."""
    overall = {s: 0 for s in STATUS_ORDER}
    per_handle = {}
    for row in rows:
        status = row["exists"]
        overall[status] = overall.get(status, 0) + 1
        handle = row["username"]
        bucket = per_handle.setdefault(handle, {s: 0 for s in STATUS_ORDER})
        bucket[status] = bucket.get(status, 0) + 1
    return overall, per_handle


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--usernames", required=True, help="file with one handle per line")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--jobs", type=int, default=4, help="parallel CLI processes (default 4)")
    ap.add_argument("--timeout", type=int, default=20, help="per-request timeout, seconds")
    ap.add_argument("--max-seconds", type=int, default=3600, help="cap per-chunk runtime")
    ap.add_argument("--site", action="append", help="limit to a site (repeatable)")
    ap.add_argument("--nsfw", action="store_true", help="include NSFW sites")
    ap.add_argument("--proxy", help="proxy URL for all requests")
    ap.add_argument("--local", action="store_true", help="use the CLI's bundled site list")
    ap.add_argument(
        "--ignore-exclusions",
        action="store_true",
        help="ignore upstream false-positive exclusions",
    )
    ap.add_argument("--sherlock-cmd", help="path to the sherlock binary")
    args = ap.parse_args()

    cmd = resolve_sherlock(args.sherlock_cmd)
    all_handles = read_usernames(args.usernames)

    # The CLI writes {username}.csv, so a handle that cannot be a filename
    # crashes it mid-run and takes the rest of that chunk with it. Drop those
    # up front and say so, rather than losing results silently.
    handles = []
    skipped = []
    for handle in all_handles:
        problem = username_problem(handle)
        if problem:
            skipped.append({"username": handle, "reason": problem})
        else:
            handles.append(handle)

    if skipped:
        print(f"Skipping {len(skipped)} handle(s) the CLI cannot check:")
        for item in skipped:
            print(f"  {item['username']}: {item['reason']}")
        print()
    if not handles:
        raise SystemExit("No usable usernames remain after validation.")

    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)
    logs_dir = os.path.join(out_dir, "logs")
    os.makedirs(logs_dir, exist_ok=True)

    print(f"Sherlock CLI: {cmd[0]}")
    print(f"{len(handles)} handle(s), {args.jobs} parallel job(s)")
    print(f"Output: {out_dir}\n")

    chunks = shard(handles, args.jobs)
    results = []
    with ThreadPoolExecutor(max_workers=len(chunks)) as pool:
        futures = [
            pool.submit(
                run_chunk,
                chunk,
                os.path.join(logs_dir, f"chunk{i + 1}"),
                args,
                cmd,
            )
            for i, chunk in enumerate(chunks)
        ]
        for fut in futures:
            res = fut.result()
            results.append(res)
            note = " TIMED OUT" if res["timed_out"] else ""
            print(
                f"  chunk done: {len(res['chunk'])} handle(s), "
                f"{res['elapsed_s']}s, exit {res['returncode']}{note}"
            )

    rows = []
    for res in results:
        rows.extend(collect_rows(res["dir"]))

    if not rows:
        print("\nNo rows produced. Check the logs in", logs_dir)
        return 1

    csv_path = os.path.join(out_dir, "results.csv")
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    overall, per_handle = summarize(rows)
    candidates = [
        r
        for r in rows
        if r["exists"] in ("Claimed", "WAF") and r["url_user"]
    ]

    payload = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "sherlock_cmd": cmd,
        "handles": handles,
        "skipped": skipped,
        "chunks": results,
        "summary": {
            "total_rows": len(rows),
            "by_status": overall,
            "per_handle": per_handle,
        },
        "candidates": candidates,
        "rows": rows,
    }
    json_path = os.path.join(out_dir, "results.json")
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)

    print(f"\nRows: {len(rows)}")
    for status in STATUS_ORDER:
        print(f"  {status}: {overall.get(status, 0)}")
    print(f"\nCandidates to verify: {len(candidates)}")
    print(f"Wrote {csv_path}")
    print(f"Wrote {json_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
