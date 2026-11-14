---
name: ai-writing-detector
description: Audit prose for AI writing patterns grounded in two empirical studies (Clark, Martin & Mahowald 2026 on syntactic compression tells; Reinhart et al. 2025 PNAS on noun-heavy register) and rewrite flagged sentences in a more human way. Use whenever the user asks to check whether text "sounds AI", detect or remove AI writing patterns/tells, "humanize" a draft, audit AI-assisted prose before submission or sending, or review any paragraph/section/email/abstract where AI authorship is suspected. Targets syntax and register — dropped relativizers, denominal verbs, inanimate subjects, noun stacks, participial attaché clauses, nominalizations, that-subject clauses, grandiose vocabulary — which lexical banned-word lists miss. Distinct from econ-humanizer-plus (word-level econ cleanup): this skill finds the patterns first, then rewrites.
---

# AI Writing Detector

Audit text for the grammatical and rhetorical patterns that empirically distinguish LLM writing from human writing, then rewrite the flagged sentences so a human would plausibly have written them.

## Why AI text reads as AI

Both source papers converge on one cause: post-training (instruction tuning, verifiable rewards, length pressure) rewards *information density* over *ease of comprehension*. Human language is optimized for communicative success — optional words included, information spread evenly, related words kept adjacent. AI text compresses: it skips optional words, converts verbs to nouns, packs modifiers into stacks, and attaches participial clauses instead of writing finite ones. The result is grammatical but out-of-distribution for human prose, and psycholinguistically costlier to read.

The unifying editing test for every finding: **would a competent human writer have spent the extra tokens on the longer variant?** If yes, the compressed variant is an AI tell.

## Procedure

1. Read the full text once before flagging anything.
2. Run Pass A (compression tells), then Pass B (register tells), then the lexical quick-scan. Mark spans as you go.
3. Produce the findings report (template below), ranked by severity.
4. Offer rewrites. If the user asked only to detect, stop at the report. If they asked for a rewrite, apply it — otherwise ask before editing files.

Calibrate strictness to stakes: an exploratory draft gets a light pass; anything outbound (submission, email, slides) gets everything flagged.

## Pass A — Compression tells (Clark et al. 2026)

Frontier models overuse these because each packs meaning into fewer tokens. All six survive paraphrase control, so none is "just how the content needed to be said."

**A1. Reduced object relative clauses — omitted "that".** Models systematically drop the optional relativizer: "the effect we identify", "a first name he'd never hear anyone use". Detection: relative clause with no subject after the noun ("the X [pronoun] [verb]"). Rewrite: restore "that", or restructure so the head noun is adjacent to its verb. Do not blanket-insert — restore where the reader must re-parse.

**A2. Ad-hoc denominal verbs.** Novel noun→verb conversions: "calendar it", "footnote it", "sweep the codebase". Conventionalized ones are fine ("email", "benchmark", "google"); the tell is a conversion the reader has never seen, which forces part-of-speech re-evaluation. Rewrite: write the phrase out ("put it on the calendar").

**A3. Inanimate subjects with animate verbs.** "The regression swallows small firms", "this asymmetry bites", "the conversation is eating its own tail". Violates selectional restrictions; readers use animacy as a parsing cue and must reanalyze. Rewrite: literal verb ("causes a problem", "absorbs") or give the verb a human subject.

**A4. Stacked noun compounds (3+ nouns).** "horror movie soundtrack generator", "reader-patience budget", "effect-size distribution shift detector". Bracketing ambiguity disrupts reading. Rewrite: unpack with a preposition ("a detector of distribution shifts in effect sizes") or cut the stack to two nouns.

**A5. Long dependencies.** Subject and verb, or verb and object, separated by intervening material. Human language minimizes dependency length; LLMs with large attention windows don't. Rewrite: keep related words adjacent — move heavy constituents to the end or give them their own clause.

**A6. Unattested n-grams.** Novel word pairings ("verified red against", "reader-patience budget"). Not banned words — rare *combinations*. Human writers coin compounds deliberately; AI text does it by default. Rewrite: attested collocation, unless the coinage genuinely earns its place.

## Pass B — Register tells (Reinhart et al. 2025)

Instruction-tuned models write a noun-heavy, informationally dense register and do not adjust it to genre — the deepest tell. These four features are the generalizable findings (present in every instruction-tuned model tested):

**B1. Present participial attaché clauses — top priority.** The largest measured effect in either paper (up to 5.3× human rate, d = 1.38): "Bryan, leaning on his agility, dances around the ring, evading Show's heavy blows." Detection: comma + `-ing` clause before, after, or between main clauses. Rewrite: finite clause or separate sentence — "Bryan leans on his agility and dances around the ring. He evades Show's heavy blows."

**B2. Nominalizations — 1.5–2× human rate.** Actions carried by nouns instead of verbs: "the reduction of deforestation, habitat destruction, and pollution, while also promoting sustainable consumption patterns" (four in one sentence). Detection: -tion/-ment/-ance/-ence nouns whose verb is available. Rewrite: restore the verb — "reduces deforestation, destroys habitats, cuts pollution". Keep technical terms that are genuinely nominal in the field (portfolio formation, maturity mismatch).

**B3. 'That'-clauses as sentence subject — 2.6×.** "That the effect persists suggests…" Rewrite: state the fact, then comment — "The effect persists. This suggests…"

**B4. Phrasal coordination — 1.9×.** Three-item noun/phrase lists ("deforestation, habitat destruction, and pollution") where humans vary clause structure. Rewrite: one clause, or restructure so the three items are not parallel nouns. Flag only when every list in a paragraph is a noun triple — a single well-earned triple is not a tell.

**B5. Missing author stance.** AI prose underuses human subjects and epistemic stance markers. Academic writing conventionally puts the authors in the sentence: "we find", "we read this as", "we chose to". A passage with zero first-person judgment verbs reads as machine-authored. Rewrite: restore stance where the argument makes a choice.

## Lexical quick-scan

Words measured at 100×+ human rates in LLM output: camaraderie, tapestry, intricate, palpable, amidst, underscore, solace, vibrant, fleeting, unspoken, unravel, ignite, cacophony, grapple. These share two properties: they connote complex interrelation and positive valence, and they belong to fiction. The tell is **genre misalignment** — the sentence reads as if the model kept its fiction register in an academic paper or email. The test is not "is this word on a list" but "would this word appear in a published paper / professional email in this genre?" Extend the same test to any sentiment-laden or grandiose word the list misses.

Note: lexical overrepresentations are model-specific and date quickly; the structural features in Passes A and B generalize. Weight structural findings above word findings.

## What not to flag

- Conventional denominal verbs, technical terms, and field-natural vocabulary (pass-through, extensive margin).
- Passives in methods sections where the actor is genuinely irrelevant — institutional convention, not an AI tell.
- A single em-dash, parenthetical, or occasional long sentence. Over-sanitization is itself an AI tell; human writing varies.
- Negative empirical results, institutional rules, and definitional negations ("non-overlapping") — plain negated verbs stating facts.
- Anything the user's own voice does deliberately (check against their prior prose when available).

## Rewriting principles

- Restore what compression removed: optional words, verbs, finite clauses, the author.
- Preserve meaning exactly — this is a register transplant, not a content edit. Keep all numbers, citations, and technical terms.
- Vary sentence length; do not produce uniform medium-length sentences (that trades one tell for another).
- Prefer the reading a human produces: related words adjacent, claims in active voice, stance attributed to "we"/the writer.
- After rewriting, re-scan the output once — rewrites can introduce new tells (especially participial clauses while "smoothing").

## Report template

```
## AI-writing audit — [file/section]

**Verdict:** [Clean | Light | Moderate | Heavy] — one sentence on the dominant pattern.

**Density:** [N] tells in [M] sentences ([t] per sentence). Dominant: [tell names].

| # | Sev | Quote | Tell | Why it costs the reader | Rewrite |
|---|-----|-------|------|------------------------|---------|
| 1 | ●●● | "…" | B1 participial | … | "…" |
| 2 | ●● | "…" | A3 inanimate subj. | … | "…" |

Severity: ●●● = structural, systematic (fix always) · ●● = clear tell (fix unless deliberate) · ● = borderline (author's call).
```

Then, if rewriting: the revised text with changes applied, plus a one-line note of anything deliberately left alone.

## Evidence

Rates, effect sizes, and citations for every finding are in `references/paper-evidence.md`. Read it when the user asks why a pattern is flagged, when calibrating severity for a high-stakes document, or when extending the checklist to a pattern not covered here.
