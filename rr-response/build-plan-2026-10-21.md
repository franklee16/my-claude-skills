# Plan: Journal Revision-Response Skill (`rr-response`)

## Context

Frank has two evidence-based guides (distilled from 8 real referee-report/response-letter pairs, one a documented failure) in `Input/R&R Sample/`:

- `response_strategy_guide.md` — **decision layer**: 10 governing rules, 6 triage passes, move-selection decision tree, 11 tough-comment protocols, evidence placement hierarchy, concession economy, red lines, failure taxonomy, pre-send checklist.
- `response_letter_style_guide.md` — **execution layer**: letter skeleton, voice, comment taxonomy (a–h), verbatim phrase banks, formatting conventions.

The workflow currently lives only in the R&R Sample folder CLAUDE.md, so it fires only when working inside that folder — but real R&R responses happen in active project folders. A user-level skill makes it trigger anywhere, gives it lifecycle structure (intake → triage → plan → draft → audit), and adds enforcement the folder rules lack (pointer/number provenance, phrase-bank discipline, isolated critics).

## Verified facts (exploration + checks)

- **No name collision**: nothing named `rr-response` / `referee-response` / `response-letter` in `~/.claude/skills/`, `Frank-OS/.claude/skills/`, or `barrios-skills/`.
- **Style guide has two byte-identical masters** (MD5 `7bd5be7d…`): `Input/R&R Sample/response_letter_style_guide.md` and `Style/response_letter_style.md` (the latter is wired into `academic-twin`'s §3 routing). Strategy guide exists only in R&R Sample. Masters = R&R Sample (the distillation pipeline's output location).
- **Overlap**: `paper-revision` (generic 10-step workflow, own letter template + parser scripts) and `revise` (classification → routing → letter) already draft letters — neither references the guides; both are generic, not Frank's voice. `academic-twin` routes R&R letters to the Style/ mirror. `strategic-revision` = DAG planning only.
- **House convention** (paper-slides / academic-twin): live Dropbox file is authority; bundled `references/` copy is fallback; offer refresh on divergence.
- **LaTeX precedent** in `ETFcomove/response_to_R9.tex` / `response_to_R10.tex` / `response_to_editor.tex`: `article` class, centered title, italics convention announcement, `enumerate`+`\setcounter{enumi}` preserving referee numbering, `\textbf{Response:}` label, `quote` blocks for pasted prose, landscape Table R# appendix; editor letter uses `letter` class + hand-rolled `thebibliography` stub.
- **No templates/trackers on disk** under R&R Sample — assets will be new.

## Skill design

### Architecture

```text
~/.claude/skills/rr-response/
├── SKILL.md                      # <300 lines: workflow, gates, protocol INDEX (trigger→name→§ref),
│                                 #   loading discipline, hard rules. ZERO example phrasings,
│                                 #   ZERO protocol sequences (else the model drafts from SKILL.md
│                                 #   and never opens the phrase banks).
├── references/
│   ├── strategy.md               # copy of R&R Sample strategy guide + pinned SOURCE header
│   │                             #   (# SOURCE: <path> @ <date> <first-line-hash>)
│   ├── style.md                  # copy of R&R Sample style guide + SOURCE header
│   └── presend_checklist.md      # merged audit checklist (strategy §10 + red lines incl. evaluative-
│                                 #   discounting/scope patterns + style §10) — the critics' criteria file
├── assets/
│   ├── letter_template.tex       # derived from ETFcomove R9 exemplar + style §2 defaults;
│   │                             #   "% copy verbatim from style.md §5.x" pointers at ritual slots
│   ├── editor_letter_template.tex
│   └── critic_brief.md           # isolated-critic spawn template (2 lenses, scored-report format,
│                                 #   explicit "no drafting rationale provided" isolation clause)
├── scripts/
│   ├── extract_comments.py       # pdf/docx/txt → comments_extracted.md (adapt paper-revision's
│   │                             #   parse_referee_report.py; pymupdf/pandoc per global rules)
│   └── letter_audit.py           # mechanical audit (see Phase 4)
└── evals/
    └── evals.json                # test prompts + assertions (skill-creator schema)
```

Output layout per project: `<project>/response/round_N/` holding `comments_extracted.md`, `response_plan.md`, `referee_<id>/letter.tex`, `editor_letter.tex`, `audit/`.

### Workflow (5 phases in SKILL.md)

**0 — Intake & extraction.** Collect referee report(s) (PDF→pymupdf, DOCX→pandoc, scans→smart-ocr), *the editor/decision letter* (acceptance condition usually lives there), manuscript versions or change log, `/revise` tracker if present, prior-round letters (round ≥2: mark comments new vs re-raised; diff prior hatches/promises vs current actions). Run `extract_comments.py` → `comments_extracted.md` with stable IDs (R1-C3), nesting preserved. **Verbatim gate**: user confirms the extracted inventory before triage. Guide sync check (SOURCE header hash vs R&R Sample masters; warn on divergence).

**1 — Triage.** Full read of `references/strategy.md` before coding any comment. Six passes + acceptance condition (printed at top of plan) + §7.2 one-construction-many-debts arbitrage scan + cross-referee conflict map. Escalation flags: DISAGREE is the *output* of the strategy guide's hard gates ("would this require saying the referee is wrong?"), matching `rules/revision.md`; escalate to Frank before drafting, and never over-apply it to dodge work.

**2 — Response plan** → `response_plan.md` (persists across sessions). One unified row per comment: threat×type | revision.md class | style bucket (a–h) | move/protocol | evidence needed | change-status (reconciled against tracker — letter may claim only Completed changes; In-Progress → placeholder) | placement (§5.1) | hatch. Ordered: escalations first, then MAJORs **each with recommended move AND runner-up + trade-off**, then MINORs as a batch block. **Frank redlines moves, not just approves** — decision forum, not rubber stamp.

**3 — Draft as a set.** Full read of `references/style.md` before writing any letter text (re-read if session compacted). Draft order: shared evidence ledger + summary-of-major-changes block (drafted once, quoted across letters per P7) → per-referee letters (stricter-referee placement rule) → editor letter (drafted last, mirrors decision letter; arbitration sentence identical across all letters). Before writing any concession/pushback/hatch/ritual sentence, locate the matching §5/§6 bank entry and copy it, adapting only substance; **if no template exists for a needed move, STOP and report the gap — never invent a phrasing, never attribute one to prior letters** (folder hard rule).

**Provenance hard rules** (the #1 runtime failure mode is hallucinated pointers/numbers — the model usually lacks the revised manuscript):

- Pointers (Section/page/table) only from input artifacts; otherwise `[Section ?, p. ? — CONFIRM]`.
- Every coefficient/t-stat from an input artifact; pending → `[t-stat TBD]`, never estimated.
- Letter is not send-ready until unresolved placeholders = 0 (style §8.11 P5 anti-pattern).
- Provenance tags live in sidecar comments (`% SRC:`), never the letter body.

**4 — Audit & critique.** (1) `letter_audit.py` mechanical pass → fix: forbidden phrases (extended: "respectfully disagree|you are wrong|with all due respect|referee is mistaken" **plus** evaluative-discounting family "not an important concern|does not add much value|beyond the scope"), hatch presence on every decline, placeholder count, pointer-vs-artifact match, verbatim-diff of italic blocks vs `comments_extracted.md`, four-beat structure per block, no `[P#]` tags leaked. (2) **Two context-isolated critics** via `assets/critic_brief.md` (per global high-stakes rule): Critic A — compliance/verbatim/phrase-provenance (letter + comments_extracted + style.md + checklist); Critic B — strategy/red-lines/move-quality, round-2 escalation risk (letter + comments + strategy.md §§3–4, 8–10). Scored reports, fixes-not-rewrites; worker implements. (3) Zero-placeholder check + LaTeX compile check (MiKTeX file-in-PATH gotcha documented). (4) Cross-letter consistency check (no contradictions, identical arbitration sentences, consistent old→new mappings). (5) Frank's confirmation — outbound rule; never auto-send.

**Precedence rule** (state in SKILL.md): the genre guide's attested vocabulary ("robust", "does not materially affect", "may not be necessarily inconsistent"…) wins over global anti-slop deletion lists for this artifact; anti-slop applies to everything the guide does not cover.

**Ownership boundary**: manuscript-revision tracking stays with `revise`/tracker; this skill *reads* the tracker and writes only letter artifacts.

### Trigger description (draft, tuned during description-optimization later)

Pushy, bilingual trigger coverage: "revise and resubmit", "R&R", "referee report(s)", "reviewer comments", "response letter", "回复审稿人", "审稿意见回复", "respond to the referee/reviewer/editor" — positioned as the single letter-drafting entry point in Weikai Li's voice from his 8 real R&R pairs (strategy + style guides + phrase banks), distinct from generic revision-tracking skills.

## Decisions (user, 2026-10-21)

1. **Routing: minimal** — repoint `academic-twin` §3 routing row to this skill; leave `revise` and `paper-revision` untouched. Residual risk: they still compete for triggers, so the skill's `description` must win the common phrasings — description-optimization loop is the follow-up lever (offer after the skill stabilizes).
2. **Output format: Markdown default** — `.md` letter draft for fast iteration (style guide §11 worked example is already Markdown-shaped: italics for comments, blockquotes for pasted prose). LaTeX/DOCX conversion at finalize step; both `.tex` templates ship as conversion assets. Compile check applies only when LaTeX output is requested.
3. **Eval: standard loop** — 2–3 prompts × 2 arms (with-skill vs no-skill) × 1 seed; scripted `letter_audit.py` scoring + one judge-agent for move-selection anatomy.

## Build steps

1. **Routing (minimal)**: (a) repoint `academic-twin` persona §3 routing row "R&R response letter" → this skill (edit `~/.claude/skills/academic-twin/references/my-academic-voice.md`; follow the existing paper-slides takeover pattern); (b) one line in R&R Sample `CLAUDE.md` pointing at the skill so folder rules and skill agree. No changes to `revise` or `paper-revision`.
2. Create skill tree; copy both guides into `references/` with pinned SOURCE headers (masters = R&R Sample paths); write `presend_checklist.md`.
3. Write SKILL.md (workflow above; zero phrasings; loading discipline; Markdown-primary with LaTeX/DOCX conversion at finalize).
4. Build `assets/`: `letter_template.tex` + `editor_letter_template.tex` (ETFcomove-derived, conversion targets) + `critic_brief.md`.
5. Write `scripts/extract_comments.py` (adapt paper-revision's parser; pymupdf/pandoc) + `scripts/letter_audit.py` (works on the Markdown letter).
6. Create eval fixtures: synthetic referee report (txt/PDF) engineered with 3 discriminating tough comments — substitution threat (4.1 anatomy), contradiction-with-published-paper + removal temptation (4.3 + red line 3), logical trap + smallness + direct question (red line 4 + 4.6 + 4.11) — plus minor typos and an editor decision letter with an acceptance condition. No real-paper content.
7. Write `evals/evals.json` (prompts + assertions; assertions: verbatim-diff vs extraction, extended forbidden-phrase regex, hatch-on-decline, no-unverified-pointers, judge-scored move anatomy).
8. **Run standard eval loop**: spawn with-skill AND baseline subagents in the same turn → `~/.claude/skills/rr-response-workspace/iteration-1/eval-*/`; capture timing.json per run.
9. Draft assertions while runs proceed; grade on completion (scripted audit where possible + judge-agent with strategy.md in context); aggregate benchmark; analyst pass.
10. Generate viewer (`generate_review.py --static`), Frank reviews, read feedback.json, improve skill, iterate.
11. Session close: append SESSION_REPORT.md + research journal entries (global logging rule).

## Verification

- Eval runs confirm the skill triggers and the with-skill arm: verbatim italic comments (string-diffed vs extraction), correct move anatomy on the 3 tough comments (judge-agent), zero forbidden/evaluative-discounting phrases, hatches on every decline, no unverified pointers (all match artifacts or are explicit placeholders).
- Mechanical: `letter_audit.py` passes on a clean run; `.tex` templates compile on this machine's MiKTeX (spot-check once).
- Routing: `academic-twin` hands off cleanly; R&R Sample CLAUDE.md and SKILL.md agree.
- Frank's qualitative review via the viewer; iterate until satisfied.
