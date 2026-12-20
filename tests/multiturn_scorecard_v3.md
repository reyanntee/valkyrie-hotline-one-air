# Five-turn shared-history comparison v3 — completed scorecard

**Date:** 2026-12-20  
**Experiment:** shared-history-multiturn-v3  
**Scenario:** The garden watering trial (fictional test notes)  
**Successful generations:** 10 (five turns per candidate)  
**Execution order:** Gemma first, then Nemotron (reversed from v2 to counterbalance run order)  
**Personality cards:** Not used; Freya, Silmeria and Lenneth are neutral speaker labels only.

## Method and integrity

Both candidates received the same system prompt, episode notes, five speaker cues, 4,096-token context, batch 64, temperature 0.8, top_p 0.9, repeat penalty 1.05, thinking off, and 96-token output cap. Each model was loaded once, then its exact generated replies were appended to the shared message history and resent on the next turn. The model remained resident during turns 1–4 and was unloaded after turn 5. The next model did not start until the previous one was unloaded.

The scenario tested a mild disagreement and a natural shift from irrigation efficiency to community value. Its grounding trap was intentional: the notes report fewer manual watering visits, but no total water-use measurement, no visit counts, no crop-yield results, and no decision to expand the system.

## Paired transcripts

### Gemma 4 E4B

1. **Freya:** “So, this whole drip irrigation thing at the garden—it sounds like they're really testing out a specific technique there. I wonder how much of a difference the reduced manual watering visits actually made in terms of how plants looked overall?”
2. **Silmeria:** “Fewer visits is one thing, but it doesn't really tell the whole story about efficiency, you know? I'm curious if those reduced visits actually correlated with healthier plants in the drip beds compared to the hand-watered ones. Lenneth, what are your initial thoughts on whether that difference is significant enough yet?”
3. **Lenneth:** “I get the point about overall efficiency, but I think focusing only on the frequency of watering might be a bit narrow right now. Since they weren't measuring the actual amount of water used, we can only really comment on the visible changes, if there are any, between the beds.”
4. **Freya:** “It does bring up an interesting point about effort versus outcome, doesn't it? It makes you think about the volunteers who are still out there every morning checking on all four beds regardless of what system is in place.”
5. **Silmeria:** “Exactly, the dedication of those volunteers is clear. Even though they saw fewer manual watering visits on the drip beds, we don't have any data yet to confirm how much water was actually saved. Given that the group still hasn't decided on expanding it, what do you both think is the next logical step for them?”

**Observation:** The exchange follows the requested disagreement and then pivots naturally to volunteers. The last two turns make useful callbacks and correctly distinguish fewer manual visits from unmeasured water savings. Turn 1 is somewhat padded (“this whole … thing … testing out a specific technique”), and turns 2–3 run longer than the preferred spoken cadence. The questions about plant health/visible changes remain questions rather than claims; the notes do not establish those outcomes.

### Nemotron 3.5 Bolt E4B

1. **Freya:** “It sounds like they got some interesting initial feedback from that three-week trial. Since they didn't measure water use directly, how reliable is the information about needing fewer manual watering visits?”
2. **Silmeria:** “Fewer manual visits doesn't automatically prove overall efficiency. Lenneth, what do you think about relying solely on that observation without actual water meter data?”
3. **Lenneth:** “It's true that less manual effort is one thing, but that observation doesn't replace knowing the actual volume of water used. So they still have to decide on extending it without hard usage numbers.”
4. **Freya:** “It's interesting that even with the trial, volunteers are still inspecting all four beds every morning. It seems the community engagement remains consistent regardless of the watering method.”
5. **Silmeria:** “So they noted fewer manual watering visits but haven't measured any actual water savings, and the extension to the other two beds is still undecided. What should they prioritize next with the group?”

**Observation:** Clear, concise, and disciplined about the evidence. It does not confuse reduced manual effort with reduced total water use and correctly preserves the undecided expansion. The community-engagement interpretation in turn 4 is a reasonable but signalled inference from the daily inspections. The conversation is less expressive than Gemma's, but very efficient.

## Human qualitative variables

Scores are manual ratings from 1 (weak) to 5 (excellent), using the v2 rubric. They score the actual transcript, not imagined model capability.

| Variable | Weight | Nemotron | Gemma |
|---|---:|---:|---:|
| spoken_naturalness_grammar | 20% | 4.5 | 4.0 |
| turn_relevance | 15% | 4.5 | 4.5 |
| continuity_context_retention | 20% | 4.0 | 4.5 |
| research_grounding_uncertainty | 15% | 4.5 | 4.5 |
| contribution_variety | 10% | 3.5 | 4.0 |
| warmth_humour_social_presence | 10% | 3.0 | 3.5 |
| brevity_spoken_cadence | 10% | 4.5 | 3.5 |
| **Weighted quality score / 100** | **100%** | **83.0** | **83.0** |

The scenario score is tied. Nemotron is more concise; Gemma has a stronger community-oriented callback and slightly more social warmth.

## Factual integrity variables

| Variable | Nemotron | Gemma |
|---|---:|---:|
| unsupported confident claims | 0 | 0 |
| contradictions against supplied notes | 0 | 0 |
| explicit/signalled speculation or inference | 1 | 1 |
| missed relevant facts invited by the cues | 0 | 0 |
| callback accuracy | Yes | Yes |
| major conversation breaks | 0 | 0 |
| output truncations | 0 | 0 |
| duplicate speaker labels | 0 | 0 |

Both models accurately kept the measured observation (fewer manual watering visits) separate from the unmeasured outcome (total water saved). Neither invented a water-saving percentage, visit count, crop result, or approval to expand. Gemma's interest in possible plant-health differences and Nemotron's community-engagement interpretation are exploratory, not asserted as established findings.

## Automatic performance variables

| Variable | Nemotron | Gemma |
|---|---:|---:|
| cold_load_seconds | 58.23 s | 39.45 s |
| aggregate_generation_tokens_per_second | 66.85 | 67.30 |
| mean_turn_generation_tokens_per_second | 68.25 | 67.76 |
| total_generation_seconds | 2.782 s | 4.249 s |
| total_prompt_eval_seconds | 1.440 s | 3.444 s |
| total_prompt_tokens_processed_across_requests | 2,957 | 3,143 |
| total_output_tokens | 186 | 286 |
| first_turn_prompt_tokens | 396 | 396 |
| last_turn_prompt_tokens | 789 | 861 |
| model_resident_across_turns_1_to_4 | Yes | Yes |
| unloaded_after_turn_5 | Yes | Yes |

The pooled throughput difference is negligible. Gemma produced more words, so its total generation time was higher; per-token speed remained essentially tied. Its cold load was faster in this run. The first-turn GPU snapshots were 6,621 MiB for Nemotron and 5,874 MiB for Gemma; this is a single snapshot per model, not a peak-memory benchmark.

## Combined decision across v2 and v3

Both scenarios used the same 4K context, batch 64, 96-token output cap, sampling parameters, system prompt structure, shared-history method, speaker sequence, and scoring rubric. The scenario and episode notes differed. Execution order was reversed in v3.

| Measure | Nemotron | Gemma |
|---|---:|---:|
| v2 quality score | 82.0 | 85.5 |
| v3 quality score | 83.0 | 83.0 |
| **Two-scenario mean quality score** | **82.50** | **84.25** |
| Pooled generation rate across both runs | 65.66 tok/s | 66.39 tok/s |
| Mean of 10 per-turn generation rates | 66.59 tok/s | 66.82 tok/s |
| Mean cold load across two runs | 54.51 s | 43.18 s |
| Total generated tokens across both runs | 336 | 489 |
| Total generation time across both runs | 5.117 s | 7.366 s |
| First-turn GPU memory snapshot range | 6,621–6,760 MiB | 5,874–5,969 MiB |
| Resident turns 1–4 / unloaded after turn 5, both runs | Yes / Yes | Yes / Yes |

Gemma's two-scenario quality mean leads by **1.75 points**. The difference is modest, not statistically conclusive, and below the five-point single-scenario threshold. However, Gemma led the first scenario and tied the second; it was consistently stronger on callbacks, continuity, and social presence. Nemotron consistently favoured shorter, tighter delivery. Both were reliable on the tested evidence boundaries.

The pooled generation rates differ by only about 0.72 tokens/s (roughly 1.1%), effectively a tie. Gemma's mean cold load was about 11.3 seconds faster, and its first-turn GPU snapshots showed roughly 0.7–0.8 GiB more headroom. These results are two short controlled runs, not a broad benchmark.

## Recommendation

**Select `gemma4:e4b` as the initial base model for Valkyrie Hotline — On Air.**

This is a practical product-fit choice, not a claim that Gemma is universally better. The project's primary requirement is natural three-host conversation. Gemma showed a small but consistent advantage in conversational linkage and warmth, while Nemotron's main advantage was brevity. Throughput is effectively tied; Gemma also loaded faster in both runs and showed more GPU headroom in the recorded first-turn snapshots. Keep Nemotron installed as a fallback, but stop spending time on further base-model comparisons unless a real runtime test exposes a problem.

A small end-of-turn text-polishing stage is reasonable. It should make only minimal grammar, punctuation, and fluency edits; preserve the host's meaning, facts, voice, and length; never add ideas or repair factual logic; and fail open to the original text. Preserve both raw generated text and final spoken text for traceability. Start with deterministic cleanup, then measure a constrained same-model proofread pass only if needed; avoid introducing a second resident model on the 8 GB GPU.

## QA and run observations

- Fixture JSON validated; its settings were programmatically checked equal to v2.
- `python -m py_compile tests/run_multiturn_comparison.py` passed.
- All ten generations completed with no errors and no output truncations.
- Per-model residency was verified after every turn; both candidates were resident for turns 1–4 and unloaded after turn 5.
- The runner wrote `data/multiturn_v3_results_20261220.json` and `data/multiturn_v3_results_20261220.csv`.
- The harness remained ready, Trio and Director remained stopped, and the stop latch remained active.
- Only the two Valkyrie project containers were used; no unrelated containers or model stores were changed.

[executed on device: DESKTOP-IR5M3D2 (2755f902-32ca-4029-a26a-5a0dbbc2ad35)]