# Conditional commentary rewrite — experiment scorecard

**Date:** 2026-12-20
**Model:** gemma4:e4b
**Status:** Isolated experiment only. Nothing is integrated into app.py or the live runtime.

## Question

Can the runner shorten only replies above 32 spoken words, preserve the original host's point and voice, avoid adding factual material, and fail open to the untouched reply when a safe rewrite cannot be produced?

## Method

The runner reads completed local transcripts and replays only over-limit turns through the same Gemma model. It does not regenerate the original host turns. Replies at or below 32 words pass through unchanged.

Settings: 4,096 context, batch 64, one gemma4:e4b instance, thinking off, rewrite output cap 64 tokens, temperature 0.15, top_p 0.9, repeat_penalty 1.05. The model remains resident across a rewrite batch and is unloaded after the last rewrite. No TTS is started.

The word counter treats contractions and hyphenated compounds as one word, and separates words joined by an unspaced em dash. Consequently, the v6 source's final turn counts as 39 words here (uses—like and room—will each contain two spoken words), whereas the older manual count was 37.

## v1 — free paraphrasing with a mechanical length gate

Source: data/multiturn_v6_results_20261220.json
Run: data/rewrite_v1_results_20261220.json and .csv

| Turn | Host | Original words | Final words | Result |
|---:|---|---:|---:|---|
| 1 | Freya | 39 | 25 | Rewrite accepted by length gate |
| 2 | Silmeria | 30 | 30 | Pass-through |
| 3 | Lenneth | 32 | 32 | Pass-through |
| 4 | Freya | 36 | 29 | Rewrite accepted by length gate |
| 5 | Silmeria | 39 | 25 | Rewrite accepted by length gate |

All three rewrites came in below 32 words. However, direct review found that turn 5 added the pending accessibility review, which was not in the original reply. Turn 1 dropped the meaningful modifier interactive. Turn 4 retained broad claims about compelling public assets and what the community truly values without resolving their weak evidence basis.

**Decision: reject v1.** A word-count-only acceptance gate is insufficient.

## v2 — extractive-only rewrite with fail-open gate

The editor is instructed to delete words only. Every candidate word must appear verbatim in the original draft and remain in the same order. The code rejects new, rephrased or reordered words, empty output, token-cap or cut-off output, and candidates over 32 words. On rejection, the original response is retained.

The extractive gate does not prove that deletions preserve every important idea. Manual review is still necessary.

### Run A — v6 source transcript (v3 persona draft)

Source: data/multiturn_v6_results_20261220.json
Run: data/rewrite_v2_results_20261220.json and .csv

| Turn | Host | Original words | Final words | Decision |
|---:|---|---:|---:|---|
| 1 | Freya | 39 | 29 | Rewrite accepted |
| 2 | Silmeria | 30 | 30 | Pass-through |
| 3 | Lenneth | 32 | 32 | Pass-through |
| 4 | Freya | 36 | 27 | Rewrite accepted |
| 5 | Silmeria | 39 | 24 | Rewrite accepted |

All five final responses met the ceiling. The three rewrites removed 34 words across the full transcript (176 to 142 words).

Manual observations:
- Freya, turn 1: removes the generic opening while retaining the protected exterior, local-history connection, preservation constraint and interactive digital installations. Main point preserved.
- Freya, turn 4: removes the café/artist-workshop example, making the reply less concrete. The original broad interpretations about compelling public assets and community values remain; the editor did not correct weak grounding.
- Silmeria, turn 5: retains the callback and practical planning point, but removes the workshops/reading-room example. The question becomes less anchored in the earlier concrete detail.

### Run B — v5 source transcript (v2 persona draft)

Source: data/multiturn_v5_results_20261220.json
Run: data/rewrite_v2_v5_results_20261220.json and .csv

| Turn | Host | Original words | Candidate words | Final words | Decision |
|---:|---|---:|---:|---:|---|
| 1 | Freya | 34 | 23 | 23 | Rewrite accepted |
| 2 | Silmeria | 37 | 29 | 29 | Rewrite accepted |
| 3 | Lenneth | 39 | 20 | 20 | Rewrite accepted |
| 4 | Freya | 36 | 22 | 22 | Rewrite accepted |
| 5 | Silmeria | 39 | 24 | 39 | Fail open: non-extractive |

The source transcript totaled 185 words. The final transcript was 133 words because four rewrites were accepted and the fifth was kept unchanged.

Manual observations:
- Freya, turn 1: removes a generic introduction and retains the preservation/function tension and digital-installation question. It drops the explicit old 1920s station reference, although that context is present earlier in the conversation.
- Silmeria, turn 2: the candidate passes the extractive gate, but deleting the phrase about a historically defined space leaves the ending 'cram too much contemporary function' awkward and less specific.
- Lenneth, turn 3: the accepted 20-word version preserves the building-age/community-use point but drops the separate idea about ensuring a design welcomes a wide range of people comfortably. This is a material omission despite passing the no-new-words check.
- Freya, turn 4: removes the proposed precedent comparison. The shortened line retains elevated and abstract language from the original.
- Silmeria, turn 5: the model changed support to supports and introduced about. The lexical-order gate rejected the candidate and preserved the original 39-word reply. This is a successful observed fail-open case.

## Combined v2 measurements

| Measure | Result |
|---|---:|
| Source turns | 10 |
| Rewrite attempts | 8 |
| Mechanically accepted rewrites | 7 |
| Pass-through turns already at or below 32 words | 2 |
| Fail-open turns | 1 |
| Final turns within 32 words | 9 / 10 |
| Total words, original to final | 361 to 275 |
| Word reduction | 86 words (23.8%) |
| Cold loads | 2 |
| Cold-load durations | 42.95 s and 40.57 s |
| Rewrite wall time including cold loads | 90.01 s |
| Approximate mean warm request cost | 0.81 s per attempted rewrite |
| Model unload after each batch | Verified |

All eight rewrite calls completed normally with done_reason=stop and below the 64-token output cap. The two cold loads dominate total wall time; when the model is already resident, measured request overhead was about 0.8 seconds per attempted reply. This is an estimate from these two short runs, not a performance guarantee.

## QA and runtime observations

- python -m py_compile passed for the experiment runner and unit tests.
- Focused unit tests passed: 10/10. Tests cover contractions and hyphens, the 32-word boundary, over-limit candidates, empty candidates, cut-off handling, token-cap handling, exact word-order retention, new-word rejection and fail-open selection.
- Actual Ollama runs used gemma4:e4b only, sequentially, with 4K context and batch 64.
- Ollama's loaded-model list was empty after each run.
- Both Valkyrie containers remained healthy; the harness /health endpoint returned ok.
- GPU usage returned to background levels after each run.
- app.py, the deployed harness, persona cards and original multi-turn runner were not edited by this experiment.
- No TTS or unrelated project/container was touched.

## Decision

**Do not integrate v1 or v2 into the live runtime yet.**

v1 demonstrates that a same-model rewrite can meet the length limit quickly, but it can add information. v2 closes that specific failure mode by making rewriting extractive and rejecting substitutions. It still cannot guarantee that the model retains every important clause, example, qualifier, callback or accessibility point. The Lenneth omission in Run B and the less natural Silmeria sentence are decisive warnings.

The next experiment should target meaning coverage, not add more wording instructions alone. A candidate should retain distinct points, concrete examples, qualifications, callbacks and questions; if it cannot do so under 32 words, it must fail open. This still requires human review across multiple replies from each host. Production persona cards remain unapproved drafts.