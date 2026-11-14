"""Fetch candidate profile pages so they can be checked for identity match.

Sherlock reports whether a URL responded, not whether the profile belongs to the
subject. This script fetches each candidate URL, strips the page to text, and
records what a human would use to decide: the final URL, page title, meta
description, and a text excerpt.

Standard library only.

Usage:
    python fetch_profiles.py --results osint/jane-doe/results.json --out osint/jane-doe/profiles.json
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

UA = "Mozilla/5.0 (X11; Linux x86_64; rv:129.0) Gecko/20100101 Firefox/129.0"

# Windows consoles default to cp1252 and raise on non-ASCII output.
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

SKIP_TAGS = {"script", "style", "noscript", "template", "svg", "head"}
BLOCK_TAGS = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section"}

MAX_BYTES = 1_500_000
EXCERPT_CHARS = 2500


class TextExtractor(HTMLParser):
    """Pull visible text and page metadata out of an HTML document."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0
        self.title = ""
        self.meta_description = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = (attrs.get("name") or attrs.get("property") or "").lower()
            if name in ("description", "og:description", "twitter:description"):
                content = attrs.get("content")
                if content and not self.meta_description:
                    self.meta_description = content.strip()
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if tag == "title":
            self._in_title = False
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            return
        if self.skip_depth:
            return
        self.parts.append(data)

    def text(self):
        # convert_charrefs=True already decoded entities during parsing.
        joined = "".join(self.parts)
        lines = [re.sub(r"[ \t\r\f\v]+", " ", ln).strip() for ln in joined.split("\n")]
        lines = [ln for ln in lines if ln]
        return "\n".join(lines)


def fetch(url, timeout):
    """GET a URL and return the final URL, status code and body."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(MAX_BYTES)
            return resp.geturl(), resp.status, body, None
    except urllib.error.HTTPError as exc:
        body = b""
        try:
            body = exc.read(MAX_BYTES)
        except Exception:
            pass
        return exc.url, exc.code, body, f"HTTP {exc.code}"
    except urllib.error.URLError as exc:
        return url, None, b"", f"{exc.reason}"
    except Exception as exc:  # socket errors, timeouts, malformed responses
        return url, None, b"", str(exc)


def decode(body):
    """Decode bytes to text, honouring the charset in the Content-Type meta tag."""
    for enc in ("utf-8", "latin-1"):
        try:
            return body.decode(enc)
        except UnicodeDecodeError:
            continue
    return body.decode("utf-8", "replace")


def process(candidate, timeout, retries):
    """Fetch one candidate URL and reduce it to identity-checkable fields."""
    url = candidate["url_user"]
    attempt = 0
    last_error = None
    while attempt <= retries:
        final_url, status, body, error = fetch(url, timeout)
        if error is None or status in (401, 403, 404, 410):
            last_error = error
            break
        last_error = error
        attempt += 1
        if attempt <= retries:
            time.sleep(1.5 * attempt)

    record = {
        "username": candidate.get("username", ""),
        "site": candidate.get("name", ""),
        "url_user": url,
        "status": candidate.get("exists", ""),
        "http_status": status,
        "final_url": final_url,
        "title": "",
        "meta_description": "",
        "text": "",
        "error": last_error,
    }

    if not body:
        record["error"] = last_error or "empty response"
        return record

    source = decode(body)
    extractor = TextExtractor()
    try:
        extractor.feed(source)
        extractor.close()
    except Exception as exc:
        record["error"] = f"parse error: {exc}"

    text = extractor.text()
    record["title"] = re.sub(r"\s+", " ", extractor.title).strip()
    record["meta_description"] = re.sub(r"\s+", " ", extractor.meta_description).strip()
    record["text"] = text[:EXCERPT_CHARS]
    if not record["error"] and not text.strip():
        record["error"] = "no readable text"
    return record


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", required=True, help="results.json from run_checks.py")
    ap.add_argument("--out", required=True, help="output JSON path")
    ap.add_argument("--jobs", type=int, default=6, help="parallel fetches (default 6)")
    ap.add_argument("--timeout", type=int, default=20, help="per-request timeout, seconds")
    ap.add_argument(
        "--retries", type=int, default=1, help="retries for transient network errors"
    )
    ap.add_argument(
        "--only",
        choices=["claimed", "waf", "all"],
        default="all",
        help="which candidate rows to fetch (default all)",
    )
    ap.add_argument("--limit", type=int, default=0, help="cap number fetched (0 = no cap)")
    args = ap.parse_args()

    with open(args.results, encoding="utf-8") as fh:
        payload = json.load(fh)

    candidates = payload.get("candidates")
    if candidates is None:
        candidates = [
            r
            for r in payload.get("rows", [])
            if r.get("exists") in ("Claimed", "WAF") and r.get("url_user")
        ]
    if args.only != "all":
        wanted = "Claimed" if args.only == "claimed" else "WAF"
        candidates = [c for c in candidates if c.get("exists") == wanted]
    if args.limit:
        candidates = candidates[: args.limit]

    if not candidates:
        print("No candidates to fetch.")
        return 0

    print(f"Fetching {len(candidates)} profile page(s) with {args.jobs} parallel worker(s)")

    records = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = [
            pool.submit(process, c, args.timeout, args.retries) for c in candidates
        ]
        for i, fut in enumerate(futures, 1):
            rec = fut.result()
            records.append(rec)
            flag = rec["error"] or "ok"
            print(f"  [{i}/{len(candidates)}] {rec['site']}: {flag}")

    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(
            {
                "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "count": len(records),
                "profiles": records,
            },
            fh,
            indent=2,
            ensure_ascii=False,
        )

    readable = sum(1 for r in records if r["text"])
    print(f"\nFetched {len(records)} page(s); {readable} had readable text.")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
