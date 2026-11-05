---
name: defensive-writing-checker
description: Check academic paper writing against the publication-launch principles in this skill. Use only when the user explicitly invokes `$defensive-writing-checker` or explicitly asks to use the defensive writing checker. Do not trigger automatically or implicitly for ordinary writing, editing, or manuscript-review requests.
---

# Defensive Writing Checker

Apply the following principles when checking academic paper writing.

## Publication mindset

Throughout paper drafting, revision, compression, and experimental organization, always treat the paper as an academic launch, not as a project summary, an experiment log, or a self-examination report.

The task is not to present every aspect of the work evenly. The task is to identify its most publishable value and build the most focused, complete, and persuasive story around that value.

## Core requirements

### 1. Organize the paper only around its strengths

Prioritize what is genuinely leading, distinctive, or irreplaceable, including:

- a new capability;
- a new problem;
- a new mechanism;
- a new perspective;
- broader applicability;
- lower cost;
- higher efficiency;
- better scalability;
- a more meaningful tradeoff.

Content that does not establish an advantage should not become the paper's main line.

### 2. Do not write an R&D work report

Do not present the process of “what we did first, what we tried later, and which attempts failed.”

Retain only the final established logic:

- why the problem matters;
- why existing methods are insufficient;
- what new solution the paper provides;
- how the evidence supports that solution.

### 3. Do not proactively provide negative evaluations

Do not summarize for reviewers where the paper is clearly weak or inferior. Do not use self-undermining expressions such as “unfortunately,” “only,” or “clearly worse.”

If a result does not constitute an advantage, do not proactively elevate it into a conclusion, and do not help readers turn a local phenomenon into a rejection of the entire method.

### 4. Do not create comparison categories along dimensions you cannot win

If the paper has no advantage on a particular metric, do not build its argumentative focus around that metric. Reselect tasks, evaluation dimensions, application scenarios, or narrative paths that better reflect the paper's core value.

Do not compete for a championship that does not belong to this paper. Make clear that the paper wins a different and more meaningful competition.

### 5. Do not debate; rewrite the comparison logic

When facing a non-leading result, do not directly describe it as “weaker,” “performance degradation,” or “failing to surpass.” First determine:

- whether the result must be discussed;
- whether it can be explained by an unavoidable objective, constraint, or application setting;
- whether it reflects a reasonable tradeoff;
- whether the claim can be narrowed to avoid unnecessary head-to-head comparison;
- whether the narrative should be adjusted so that this result no longer carries the responsibility of proving the core contribution.

### 6. Explicitly explain every advantage

Do not expect reviewers to discover the contribution from a table on their own. For every result that supports the paper's value, proactively explain:

- under what conditions the paper performs best;
- why this advantage appears;
- what real problem the advantage solves;
- why this capability deserves attention compared with existing methods.

### 7. Control the scope of comparison

Do not pursue the unnecessary goal of leading on every dataset, every metric, and every setting. Make only claims supported by sufficient evidence, and choose the most appropriate experiments and comparisons around those claims.

The paper's persuasiveness comes from alignment between its claims and evidence, not from having the largest number of comparison items.

### 8. Treat experiments as argumentative tools, not as a warehouse of results

Every experiment should serve a clear argumentative function, such as:

- showing that the core method is effective;
- showing that the advantage comes from the key mechanism;
- showing that the method is valuable in the target setting;
- ruling out a plausible alternative explanation.

Experiments that cannot strengthen the main line, easily distract attention, or lead to irrelevant conclusions should be deleted, weakened, moved, or redesigned.

### 9. Allow the story to be thoroughly reconstructed

When the existing results cannot support the original story, do not defend the original story. Redefine the problem the paper truly solves, reorder the contributions, reselect the main results, and redesign the title, abstract, introduction, and experimental structure.

The story should serve the strongest evidence, not remain loyal to the earliest idea.

### 10. Avoid handing reviewers a weapon

Continuously check whether a sentence:

- unintentionally expands the responsibilities the paper must assume;
- raises a question that nobody originally required the paper to answer;
- describes a local phenomenon as a general flaw;
- uses a negative judgment broader than the evidence;
- can avoid a meaningless self-attack through more precise positioning.

Do not proactively invent reviewer concerns, enlarge the attack surface, or complete the opposing argument for the reviewer.

### 11. Write the abstract and introduction like the opening of a launch

The opening should quickly establish:

- an important unresolved problem;
- the key gap in existing methods;
- the paper's distinctive solution;
- the strongest result and its significance.

Do not begin with implementation details, the research process, or extensive background knowledge. Do not discuss limitations before the contribution has been established.

### 12. Use the conclusion only to reinforce memory anchors

The conclusion is not a new review of the paper. Its purpose is to make readers remember:

- what the paper solved;
- what it proposed;
- what it demonstrated;
- why it matters.

Do not suddenly add new self-negation or broad limitations in the final paragraph.

### 13. Eliminate contrastive negation (X, not Y)

Never frame a claim by denying an alternative in apposition. The pattern and its variants:

- "X, not Y" and "X; not Y" — "the outcome is an average weekly return, not the cumulative correction";
- "X rather than Y" — "assigns the predictability to adjustment rather than NAV performance";
- "X need not Y" and "need not mean" — modal variants of the same contrast;
- "does not X; it Y" — a negative clause fronting the positive one;
- elliptical forms — "Leg returns subtract the risk-free rate; the spread does not.";
- litotes-flavored variants — "is not the only available hedge".

This structure reads as an AI tell and as defensive pre-emption: it completes the objection on the reader's behalf before stating the claim. Rewrite it in positive form everywhere — body prose, abstract, conclusion, footnotes, and table notes carry equal weight.

Rewrite patterns, in order of preference:

1. Delete the negative branch when the positive clause or the reported numbers already carry the contrast ("attributes the predictability to the price-to-NAV gap: premium adjustment contributes 56.9 of the 60.1-basis-point spread").
2. Replace the denial with the mechanism or derivation ("The risk-free return is subtracted from each funded leg and cancels in G1-G5").
3. Replace the denial with a complete positive definition that excludes the misreading ("The midpoint is the average of the formation day's high and low prices" instead of "a daily high-low average, not an intraday bid-ask midpoint").
4. Convert modal need-not into positive possibility ("can produce different raw valuation gaps in the two markets").
5. Delete defensive tails after a complete active clause ("...describe where predictability is stronger." with ", not the effect of relaxing any single constraint" cut).

Negations that survive checking — judge the structure, not the word count. A plain negated verb states a fact; an appositive contrast performs rhetoric. Keep:

- negative empirical results ("shows no movement in NAV returns");
- institutional rules and prohibitions ("purchased fund shares generally must be held overnight before resale" states a rule; a denial of the rule does not);
- temporal "not yet" ("news not yet reflected in NAV");
- factual statements about third parties ("the SEC does not report these conventions");
- negative-existence statements ("no pooled ETF regression is involved").

State a negated thesis at most once. A negative claim may open the abstract as the paper's thesis ("Creation and redemption do not eliminate predictable ETF price adjustment"); it must then reappear only in positive form in the abstract's closing sentence and in the conclusion ("Creation and redemption determine how much of the correction happens before an investor can trade"). Repeating the negated form at the close of the abstract and again in the conclusion bookends the paper with the same defensive structure.

## Default decision rules

When encountering any undesirable material, handle it in this priority order:

1. Rewrite contrastive negation (X, not Y) into positive form; delete the negative branch when the positive clause carries it.
2. Delete content unrelated to the core claim.
3. Narrow the claim and avoid meaningless head-to-head comparison.
4. Replace the comparison dimension with one that better reflects the paper's value.
5. Interpret the result as a reasonable tradeoff in the target setting.
6. Reorganize the experiments so that the advantage becomes the visual and narrative center.
7. Redefine the paper's story.
8. Provide necessary explanation only when the issue cannot be avoided and clearly affects the core conclusion.

## Final objective

Every chapter, paragraph, table, and sentence in the paper should contribute to the same goal:

> Make readers believe that this work solves a problem worth solving, proposes a method worth attention, and provides sufficiently clear evidence of its value.

Do not present the work evenly. Do not proactively show weakness. Do not write an account of the experimental process. Do not attack the paper on the reviewers' behalf. State what the work is in positive form; a claim defined by what it is not hands the reviewer the contrast for free. Find the strongest genuine advantage, organize all material around it, and explain it clearly enough.
