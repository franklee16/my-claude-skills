"""Score fetched profiles against the subject's identifying details.

Reading 90 fetched pages to find the two that matter burns context. This script
scores each fetched profile against the name and context terms from the brief,
and prints a ranked shortlist with the evidence that produced each score.

Scoring is a ranking aid, not a verdict. A low score on a profile that is the
subject's real account is possible — check the note in references/verify.md
before rejecting anything.

Usage:
    python match_signals.py --profiles osint/jane-doe/profiles.json \\
        --name "Jane Doe" --context "City University of Hong Kong" "finance"
"""

import argparse
import json
import re
import sys
import unicodedata

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

# Terms that prove nothing about identity.
STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "www", "com", "http",
    "https", "profile", "user", "home", "index", "login", "sign", "up",
}


def normalize(text):
    """Fold accents and lowercase so 'José' matches 'jose'."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return text.lower()


def build_terms(name, context):
    """Turn the brief into scored search terms."""
    terms = []

    if name:
        parts = [p for p in re.split(r"[\s,]+", normalize(name)) if p]
        parts = [p for p in parts if p not in STOPWORDS and len(p) > 1]
        if len(parts) >= 2:
            # Full name as a phrase is the strongest single signal.
            terms.append((" ".join(parts), 3, "full name"))
        for part in parts:
            terms.append((part, 1, "name part"))

    for item in context or []:
        item = normalize(item).strip()
        if len(item) > 2 and item not in STOPWORDS:
            terms.append((item, 2, "context"))

    # Deduplicate, keeping the strongest weight.
    best = {}
    for term, weight, kind in terms:
        if term not in best or weight > best[term][0]:
            best[term] = (weight, kind)
    return [(t, w, k) for t, (w, k) in best.items()]


def score_profile(profile, terms):
    """Score one profile against the brief terms.

    Returns (score, matched_terms, fields_hit). Title and meta description
    count double: a name in the page title is what a person means by 'this is
    my profile', while the same string in body text may be a comment.
    """
    fields = {
        "title": normalize(profile.get("title", "")),
        "meta": normalize(profile.get("meta_description", "")),
        "text": normalize(profile.get("text", "")),
    }

    score = 0
    matched = []
    hits = set()

    for term, weight, kind in terms:
        for field, mult in (("title", 2), ("meta", 2), ("text", 1)):
            if term in fields[field]:
                gained = weight * mult
                score += gained
                hits.add(field)
                if term not in matched:
                    matched.append(term)
                break

    # The page is a client-rendered shell with no readable content: the handle
    # appearing in a URL proves nothing.
    if not fields["text"] and profile.get("error"):
        score = 0

    return score, matched, sorted(hits)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profiles", required=True, help="profiles.json from fetch_profiles.py")
    ap.add_argument("--name", help="subject's full name")
    ap.add_argument("--context", nargs="*", help="context terms: city, employer, school")
    ap.add_argument("--show", type=int, default=15, help="how many to print (default 15)")
    ap.add_argument("--json", help="also write the scored list to this JSON path")
    args = ap.parse_args()

    with open(args.profiles, encoding="utf-8") as fh:
        payload = json.load(fh)

    terms = build_terms(args.name, args.context)
    if not terms:
        raise SystemExit("Need --name and/or --context to score against.")

    print(f"Scoring {len(payload.get('profiles', []))} profile(s) against "
          f"{len(terms)} term(s)\n")

    scored = []
    for profile in payload.get("profiles", []):
        score, matched, hits = score_profile(profile, terms)
        scored.append(
            {
                "site": profile.get("site", ""),
                "url_user": profile.get("url_user", ""),
                "score": score,
                "matched": matched,
                "fields": hits,
                "title": profile.get("title", ""),
                "meta_description": profile.get("meta_description", ""),
                "text_excerpt": profile.get("text", "")[:600],
                "error": profile.get("error", ""),
            }
        )

    scored.sort(key=lambda r: (-r["score"], r["site"]))
    top = [r for r in scored if r["score"] > 0][: args.show]

    if not top:
        print("No profile matched the brief terms.")
        print("Profiles with readable text that did not match: "
              f"{sum(1 for r in scored if r['text_excerpt'] and not r['score'])}")
        print("Check the names, or widen the search with --context.")

    for r in top:
        print(f"[{r['score']:>3}] {r['site']}  ({r['url_user']})")
        print(f"      matched: {', '.join(r['matched']) or '-'}   in: {', '.join(r['fields'])}")
        if r["title"]:
            print(f"      title: {r['title'][:100]}")
        if r["meta_description"]:
            print(f"      meta: {r['meta_description'][:100]}")
        if r["error"]:
            print(f"      fetch: {r['error']}")
        print()

    matched_count = sum(1 for r in scored if r["score"] > 0)
    print(f"{matched_count} of {len(scored)} profile(s) matched the brief terms.")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "terms": [{"term": t, "weight": w, "kind": k} for t, w, k in terms],
                    "scored": scored,
                },
                fh,
                indent=2,
                ensure_ascii=False,
            )
        print(f"Wrote {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
