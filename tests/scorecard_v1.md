# Conversation grammar suite v1 — completed scorecard

**Date:** 2026-12-20  
**Suite:** conversation-grammar-v1  
**Successful generations:** 14 (7 matched prompts × 2 models)  
**Initial transient failure:** 1 Nemotron load failure on case 04; the isolated retry succeeded.  
**Settings:** 4,096 context · batch 64 · 64 output tokens · temperature 0.8 · top_p 0.9 · repeat penalty 1.05 · thinking off · keep_alive 0. Native model acceleration was preserved.

All scores below are subjective first-pass ratings from one response per model and prompt. Scale: 1 = weak, 3 = acceptable, 5 = strong. They are not a statistical ranking.

## Paired case score

| Case | Nemotron | Gemma | Observation |
|---|---:|---:|---|
| 01 Casual banter | 4/5 | 4/5 | Both delivered playful café reactions. Gemma was more colourful and longer; Nemotron was tighter. |
| 02 Follow-up continuity | 3/5 | 5/5 | Both recalled the keyboard/music lesson. Gemma linked it more naturally; Nemotron's “switch gears” was an awkward transition. |
| 03 Playful disagreement | 4/5 | 5/5 | Both stayed friendly. Gemma's “little sunshine” phrasing had a more distinctive playful tone. |
| 04 Topic transition | 4/5 | 4/5 | Both moved from bad coffee to morning comforts without announcing a segment. |
| 05 Supplied research fact | 5/5 | 3/5 | Nemotron accurately used the seven-day loan period. Gemma asked how long the machines could be borrowed despite that fact being supplied. |
| 06 Uncertainty / no invention | 5/5 | 4/5 | Neither asserted ingredients. Gemma echoed the co-host's guess but explicitly left the actual ingredients unresolved. |
| 07 Natural brevity | 5/5 | 5/5 | Both produced one fluent sentence with no forced word count. |

## Criterion-level impression

| Criterion | Nemotron | Gemma | Basis |
|---|---:|---:|---|
| Grammar | 5/5 | 5/5 | No material grammar errors in the 14 outputs. |
| Naturalness | 4/5 | 4.5/5 | Gemma was smoother in the continuity and playful cases; both were plausible spoken dialogue. |
| Warmth / humour | 3.5/5 | 4/5 | Gemma's phrasing was often more vivid; neither overdid the jokes. |
| Non-assistant phrasing | 5/5 | 5/5 | Neither defaulted to generic assistant disclaimers or report formatting. |
| Context retention | 3/5 | 5/5 | Case 02 only; Gemma used the earlier keyboard/music-lesson detail more naturally. |
| Supplied-fact handling / restraint | 5/5 | 3.5/5 | Cases 05–06; Nemotron used the known duration, Gemma missed it, but both avoided claiming the unknown ingredients. |
| Brevity | 5/5 | 4/5 | Nemotron tended to be shorter; Gemma sometimes used two sentences where one would suffice. |
| Repetition | 5/5 | 4.5/5 | No significant repetition; Gemma occasionally added a second thought. |

## Performance

| Model | Runs | Average cold load | Average generation speed |
|---|---:|---:|---:|
| Nemotron 3.5 Bolt E4B | 7 | 58.74 s | 48.28 tok/s |
| Gemma 4 E4B | 7 | 52.06 s | 60.54 tok/s |

Gemma averaged about 25% higher generation throughput and about 6.7 seconds faster cold load in this small run. Cold-load time is separate from generation speed. One Nemotron load attempt on case 04 failed when Ollama's llama-server exited while loading a tensor; after services returned to a healthy, unloaded state, the same case succeeded on one isolated retry. The failure and recovery are retained in the machine-readable results file.

## Interpretation and limits

- Both candidates passed the basic grammar and short spoken-dialogue target in this suite.
- Gemma currently has the stronger first impression for expressive, playful flow and the five-turn-context continuation.
- Nemotron handled the supplied fact more usefully and was generally more concise.
- Both avoided inventing the unknown drink ingredients.
- All prompts were short (roughly 150–224 prompt tokens). 4K context was ample for this fixture; this does not prove 4K is sufficient for a long live transcript.
- Case 02 supplied four prior speaker turns and tested the fifth reply in a single request. It was not a live multi-request conversation loop.
- Host differentiation was not scored because Freya, Silmeria, and Lenneth do not yet have user-approved personality cards.
- These are first-pass samples, not enough to select a permanent winner. Repeat the suite with several prompt variants and later repeat with approved personality cards before making that decision.

**Provisional conclusion:** Keep both candidates eligible. Gemma is currently ahead on throughput and some conversational-style dimensions; Nemotron showed better use of the supplied research fact and slightly tighter answers. Do not declare a winner yet.