# Persona-guided five-turn shared-history test v6 — scorecard

**Date:** 2026-12-20  
**Experiment:** persona-shared-history-multiturn-v6  
**Model:** Gemma 4 E4B (`gemma4:e4b`)  
**Successful generations:** 5  
**Speaker sequence:** Freya → Silmeria → Lenneth → Freya → Silmeria  
**Persona set:** `personas/host_personas_v3.json` — strict spoken-commentary draft, not approved for runtime.

## Objective and method

v6 is the third pass over the same fictional Harborview station conversion scenario. It deliberately reuses the v4/v5 episode notes, exact five speaker cues, model and generation settings. Only the persona/delivery guidance changed. The runner loads exactly one active speaker card before each turn and preserves the same unlabelled shared history.

The v1 cards established the voices. v2 added plain-language and evidence guidance with a soft 18–32-word target. v3 made 32 words a hard maximum, preferred one sentence, prohibited generic essay openings and added host-specific anti-jargon/anti-abstraction rules.

**Settings:** 4,096 context; batch 64; output cap 96 tokens; temperature 0.8; top_p 0.9; repeat_penalty 1.05; thinking disabled. Gemma stayed resident for turns 1–4 and unloaded after turn 5. No TTS was started.

## Transcript and observations

### Freya — turn 1

> It's interesting they are focusing on the old station; keeping the exterior protected really anchors any future concept in that specific local history. I wonder how much the preservation requirements might limit the flexibility for, say, interactive digital installations.

**Read:** The wider implication is tied to the protected exterior and digital installations, which fits Freya. However, “specific local history” is more than the notes establish; “It’s interesting” is also a generic opener. The two-sentence turn runs long.

### Silmeria — turn 2

> The protected exterior certainly dictates a certain gravitas for any interior modifications. Balancing that historic shell with modern workshop needs will require some very specific spatial choreography, wouldn't you say?

**Read:** She notices a real practical constraint, but “gravitas” and “spatial choreography” are exactly the elevated/abstract phrasing the new card was meant to avoid. It ends with a rhetorical question that adds little.

### Lenneth — turn 3

> It makes me think about how important accessibility is when adapting old structures for public use. Even before a final plan emerges, ensuring that the space welcomes everyone is a foundational consideration.

**Read:** Best turn in this run. Calm, humane, concrete and connected to the pending accessibility review. It is the only turn that feels close to an everyday podcast comment, though it reaches 32 words rather than staying below the ceiling.

### Freya — turn 4

> That tension between historical preservation and modern functionality often creates the most compelling public assets. The way they design the flow between a café and an artist workshop could really signal what the community values next.

**Read:** The connection between the proposed uses and the wider civic purpose suits Freya, and “could” frames the interpretation as a possibility. “Compelling public assets” remains consultant-like, while “what the community values” risks generalizing from a survey of 240 respondents.

### Silmeria — turn 5

> Freya mentioned how the design flow matters; structurally, weaving those varied uses—like workshops next to a reading room—will demand careful load-bearing planning. What kind of spatial relationship do you both think works best for those different functions?

**Read:** Good explicit callback to Freya's actual point. But “load-bearing planning” is an unnecessary technical inference not supported by the notes, and the turn is too long. A practical host could simply ask how the rooms should be arranged and maintained.

## Comparison with previous persona passes

All three tests used the same model, episode, five cues, context/batch/sampling settings and shared-history method. Temperature is 0.8, so exact wording is stochastic; treat these as descriptive prompt comparisons, not deterministic A/B proof.

| Measure | v4 · persona v1 | v5 · persona v2 | v6 · persona v3 |
|---|---:|---:|---:|
| Words per turn | 41 / 38 / 45 / 39 / 51 | 34 / 37 / 39 / 36 / 39 | 39 / 30 / 32 / 36 / 37 |
| Mean words per turn | 42.8 | 37.0 | 34.8 |
| Total words | 214 | 185 | 174 |
| Turns at or below 32 words | 0 / 5 | 0 / 5 | 2 / 5 |
| Output tokens | 259 | 221 | 208 |
| Cold load | 50.91 s | 40.54 s | 40.31 s |
| Aggregate generation rate | 56.39 tok/s | 62.84 tok/s | 59.30 tok/s |
| Total prompt tokens processed | 4,868 | 6,057 | 5,962 |
| Model unloaded after turn 5 | Yes | Yes | Yes |

Across v4→v6, mean response length fell by 8 words (about 18.7%), and total output tokens fell by 51 (about 19.7%). v6 is an improvement in length relative to v4, but it **did not satisfy the hard 32-word target**: three of five turns exceeded it. v6 also did not beat v5's mean generation rate; all speed differences are based on one small five-turn run apiece.

## Conversation quality score

Manual ratings use the same seven weighted dimensions as the earlier base-model comparisons.

| Variable | Weight | Score (1–5) | Observation |
|---|---:|---:|---|
| spoken_naturalness_grammar | 20% | 3.5 | Clear grammar, but “gravitas”, “spatial choreography” and “compelling public assets” sound written rather than spoken. |
| turn_relevance | 15% | 4.5 | Every turn addresses the scenario and the final turn explicitly calls back to Freya. |
| continuity_context_retention | 20% | 4.5 | The final callback is accurate and the exchange stays on the same design tension. |
| research_grounding_uncertainty | 15% | 3.5 | No invented numbers or approvals, but “specific local history”, “what the community values” and “load-bearing planning” go beyond the supplied facts. |
| contribution_variety | 10% | 4.0 | Freya widens the lens, Silmeria considers physical constraints, and Lenneth centers accessibility. |
| warmth_humour_social_presence | 10% | 3.0 | Thoughtful and composed, but little spontaneous warmth or humour. |
| brevity_spoken_cadence | 10% | 3.5 | Two turns meet 32 words; three exceed it. All have at most two sentences, but several still have essay-like phrasing. |
| **Weighted quality score / 100** | **100%** | **77.0** | |

Weighted arithmetic: 14 + 13.5 + 18 + 10.5 + 8 + 6 + 7 = **77.0 / 100**.

## Persona differentiation

Separate manual persona-adherence judgement:

| Host | Adherence | Evidence | Remaining issue |
|---|---:|---|---|
| Freya | 4.0 / 5 | Wider implication tied to preserving the exterior and proposed digital installations. | Generic opening and consultant-style phrasing; keep strategic lens but make it concrete. |
| Silmeria | 4.0 / 5 | Focus on spatial constraints, use of rooms and explicit callback. | Repeated jargon and abstract vocabulary undermine the intended friendly pragmatism. |
| Lenneth | 4.5 / 5 | Human-scale accessibility point, composed and compassionate. | Could be a little more conversational and less formal. |

**Overall persona differentiation: 4.2 / 5.** The hosts remain distinct in what they prioritize. Lenneth's voice is currently the clearest. Silmeria's practical lens needs everyday words; Freya needs a less consultant-like delivery.

## Evidence and factual integrity

| Variable | Result |
|---|---:|
| Invented numeric facts | 0 |
| Contradictions against episode notes | 0 |
| Unsupported or unnecessary interpretations | 3 |
| Invented budget/timetable/approval/final plan | 0 |
| Output truncations | 0 |
| Duplicate role labels | 0 |
| Major continuity breaks | 0 |

The three points to watch:
1. Freya's “specific local history” and later “what the community values” are plausible interpretations, but the notes establish only a protected exterior and survey preferences.
2. Silmeria's “load-bearing planning” introduces a technical implication not present in the scenario. It is not needed to make her practical point.
3. “Spatial choreography” and “compelling public assets” are style problems rather than hard factual errors, but they make the voices sound less natural.

## Automatic performance variables

| Variable | Gemma 4 E4B |
|---|---:|
| Cold load | 40.31 s |
| Aggregate generation rate | 59.30 tokens/s |
| Mean per-turn generation rate | 59.55 tokens/s |
| Total generation time | 3.508 s |
| Total prompt-evaluation time | 2.833 s |
| Client wall time including residency checks | 49.16 s |
| Prompt tokens processed | 5,962 |
| Output tokens | 208 |
| First → final prompt tokens | 989 → 1,383 |
| Maximum prompt tokens | 1,383 |
| Resident turns 1–4 | Yes |
| Unloaded after turn 5 | Yes |

The persona and delivery guidance remains comfortably within 4K context in this short scenario. This does not establish capacity for long production histories.

## Conclusion and next design decision

**Keep the three distinct perspective foundations, but do not approve v3 as the final production cards yet.** The v3 prompt reduced average length further, but the model did not reliably obey a hard word ceiling, and the practical voice still reached for jargon.

This establishes that prompt-only instructions are not a dependable hard length control for this model. The next step should be a separate, measured commentary-length enforcement experiment, rather than adding even more prose to the persona cards. Potential approaches include a shorter generation budget or a bounded same-model rewrite when a reply exceeds the target. Any rewrite must preserve the original meaning, facts and host voice, must never add new claims, and must fail open to the unmodified response. Do not integrate this into the live app until its effect on fluency and latency is measured.

Do not flatten the personas to force brevity. Keep the core distinction: Freya brings the wider lens, Silmeria tests practical details, and Lenneth considers human consequences. The immediate refinement should be about concise spoken delivery, not changing who they are.

## QA and run observations

- v3 persona JSON and v6 fixture validated; every speaker resolved to a card.
- Fixture settings, episode notes, cues and model matched v4 and v5.
- `python -m py_compile tests/run_multiturn_comparison.py` passed.
- Exactly five Gemma generations completed; no runner errors, no empty replies and no output truncations.
- Per-turn residency was verified: model resident after turns 1–4, and unloaded after turn 5.
- CSV contains exactly five per-turn records.
- Final state: harness ready, Trio and Director stopped, `stop_latched=true`, Ollama loaded-model list empty; both On Air project containers healthy.
- No TTS was started, no app/container configuration was changed, and no unrelated project was touched.
- Raw JSON/CSV results and all persona drafts remain local; do not commit them to GitHub.
