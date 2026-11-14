# Paper Evidence

Measured findings behind each tell, for calibration and for answering "why is this flagged?"

## Paper 1 — Clark, Martin & Mahowald (2026), "Why is AI-generated language so hard to understand?", arXiv:2610.29162

**Design.** Corpus of 9 frontier/near-frontier models (Claude Sonnet 5, Opus 5, Opus 5.5, Fable 5; GPT-5.6 sol/terra/luna; GLM-5; Kimi K2.5) plus small open models, across chat, coding, and essay settings. Features identified from spaCy parses; paraphrase control via round-trip translation (English→Japanese→English, NLLB-200). A feature that drops after round-trip translation is one the model chose over an available alternative — evidence the choice, not the content, produced it.

**Hypotheses tested.** H1: frontier LLMs overuse features linked to human comprehension difficulty — supported. H2: information-density pressure during post-training shifts output away from humanlike language — supported by fine-tuning a model under a length penalty (GRPO): preference for the shorter member of syntactic alternations rises with the penalty, becomes near-categorical (>98%) without KL regularization, and transfers to constructions never seen in training.

**Key facts per tell:**

- **Reduced ORCs / dropped "that"**: models under-use ORCs *with* the relativizer and over-use them *without* it — a consistent preference for skipping optional words.
- **Denominal verbs**: elevated across almost all frontier models vs. paraphrase distribution; conventionalized conversions (bottle) are human, ad-hoc ones (calendar it) are the tell.
- **Inanimate subjects with animate verbs**: elevated across models. Psycholinguistic basis: animacy is a parsing cue; mismatches elicit P600 reanalysis (Kim & Osterhout 2005; Kuperberg 2007).
- **Stacked noun compounds** (3+ nouns in modifier relationship): elevated in chat and coding; cause bracketing ambiguity (Staub et al. 2007; Cohen & Staub 2014).
- **Dependency length**: humans minimize it (Futrell, Mahowald & Gibson 2015, PNAS, 37 languages); LLMs with full attention over long contexts do not.
- **Unattested n-grams**: higher n-gram perplexity and more unattested bigrams across almost all frontier models vs. round-trip paraphrases; absent in base models, grow from base → instruct → reasoning models (Olmo base < instruct < think).
- **Gradients**: effects stronger in long multi-turn conversations than single-turn essays (compression pressure compounds over turns); Opus 5.5 measurably closer to human than Opus 5 — the divergence is a training choice, reversible by rewarding communication.

## Paper 2 — Reinhart, Markey, Laudenbach, Pantusen, Yurko, Weinberg & Brown (2025), "Do LLMs write like humans? Variation in grammatical and rhetorical styles", PNAS 122(8)

**Design.** Two parallel corpora (HAP-E n=66,320 chunks; CAP n=76,920 chunks): 12,000 human English texts across genres, first ~500-word chunk used to prompt the model to continue in the same style, output compared to the human's second chunk. Models: GPT-4o, GPT-4o Mini, Llama 3 8B/70B base and Instruct. Features: Douglas Biber's 66-category tagset; paired Wilcoxon with Bonferroni.

**Key facts per tell:**

- **Present participial clauses**: 2–5× human rate; GPT-4o at 5.3× (paired Cohen's d = 1.38) — the largest effect in either paper. Fix first.
- **'That'-clauses as subject**: GPT-4o 2.6× (d = 0.77).
- **Nominalizations**: 1.5–2× (GPT-4o 2.1×, d = 1.23). Also previously reported for ChatGPT-4 text.
- **Phrasal coordination**: GPT-4o 1.9× (d = 0.81); GPT models avoid clausal coordination, Llama variants over-use it.
- **Missing stance**: LLM text shows fewer human subjects and epistemic stance markers (replicating prior work, their ref 29).
- **Model-specific quirks** (do not generalize): GPT-4o uses agentless passives at ~half the human rate; GPT models over-use downtoners (barely, nearly), Llama variants avoid them.
- **Instruction tuning is the cause**: Llama base models track human rates closely; instruct variants diverge sharply and converge toward the GPT-4o profile. Word-choice bias is introduced by instruction tuning, not the pretraining data.
- **Vocabulary**: camaraderie 162×, tapestry 155×, intricate 119×, underscore 107×, unspoken 102×, amidst 100×, palpable 95×, solace 95×, fleeting 84×, unravel 83× (GPT-4o rates vs. humans). "Tapestry" in 23% of GPT-4o outputs, "amidst" in 27%. The words connotote complex interrelation plus positive valence — "grandiose, if hollow, summative sentences." The deeper finding is genre misalignment: unremarkable in fiction, conspicuous everywhere else; LLMs do not vary style with context.
- **Detectability**: random forest on the 66 Biber features classifies human vs. a specific LLM at 93–98% accuracy, cross-corpus. The fingerprint is structural, so it survives word-level cleanup.

## Implication for severity weighting

Structural tells (Pass A/B) are stable across model generations and survive lexical cleanup — weight them ●●●. Lexical tells date with each model release — weight them ● unless genre-misaligned.
