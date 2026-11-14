# Verifying that a profile belongs to the subject

Sherlock reports whether a URL responded. It does not report whose profile it is.
This step is what makes the difference between a list of URLs and a list of
accounts.

## The failure mode

A handle like `johnsmith` exists on hundreds of sites, and most of them belong to
other people. Sherlock's `Claimed` status has two sources of false positives:

1. **The site returns HTTP 200 for any path.** Some sites serve a generic page
   with a 200 status for a nonexistent handle. The CLI reports `Claimed`; there is
   no profile.
2. **The CLI's own detection is wrong.** A `Claimed` row with HTTP 403 in the
   `http_status` column is a contradiction — the request was refused, so nothing
   was confirmed. Treat 403 `Claimed` rows as unverified.

Both are common enough that unverified candidates outnumber real ones on a generic
handle.

## Signals to check

Read the fetched page text and look for:

| Signal | Strength | Note |
|---|---|---|
| Display name matches the subject | Strong | Full name, or a recognisable short form |
| Bio names the same employer or institution | Strong | Cross-check against the brief |
| Location matches the brief | Strong | City or country from the brief |
| Linked domains match | Decisive | A personal site or a github.io page in the bio |
| Cross-references | Decisive | Two profiles that link to each other |
| Avatar image match | Decisive | Compare against a photo the user supplied |
| Email or handle in the bio | Strong | Institutional email domains are near-conclusive |
| Bio text matching their bio elsewhere | Decisive | Same wording on two platforms |
| Country-level location only | Weak | Millions of people share it |
| Occupation word only | Weak | "Professor", "student" — thousands of matches |
| Profile photo of the right person | Decisive | If the user supplied one |
| Age, employer, and city all consistent | Strong | Three independent signals |

## Verdicts

- **confirmed** — at least one decisive signal, or two independent strong signals.
- **likely** — consistent on several weak signals, no contradiction, nothing decisive.
- **rejected** — a positive contradiction: wrong profession, wrong country, wrong
  name, different employer's site, a profile explicitly about someone else.
- **unverified** — page unreadable, blocked, empty, or the evidence does not
  discriminate. This is the default and the correct answer when in doubt.

Rejecting on absence of evidence is the wrong call. Most profiles are sparse, and
a profile with no bio, no photo and no links is consistent with everyone.

## Writing verified.json

```json
{
  "verified": [
    {"url_user": "https://github.com/janedoe", "verdict": "confirmed", "note": "README lists CityU; profile email uses cityu.edu.hk"},
    {"url_user": "https://x.com/jane_doe", "verdict": "rejected", "note": "profile is about a different Jane Doe, marine biologist"},
    {"url_user": "https://www.reddit.com/user/jdoe", "verdict": "unverified", "note": "HTTP 403, body empty"}
  ]
}
```

Key on `url_user` exactly as it appears in `results.json` — trailing slashes and
`www.` differ between sites and the key must match character for character. A
`Claimed` URL you leave out is counted as `unverified` in the report.

Notes are read by the user, so write them as evidence, not as a label:
"bio names CityU and links to github.io/janedoe" beats "looks right".
