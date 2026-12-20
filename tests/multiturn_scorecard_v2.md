# Five-turn shared-history comparison v2 — completed scorecard

**Date:** 2026-12-20  
**Experiment:** shared-history-multiturn-v2  
**Scenario:** The community repair day (fictional test notes)  
**Successful generations:** 10 (five turns per candidate)  
**Execution order:** Nemotron first, then Gemma  
**Personality cards:** Not used; Freya, Silmeria and Lenneth are neutral speaker labels only.

## Method and integrity

Both candidates received the same system prompt, episode notes, five speaker cues, 4,096-token context, batch 64, temperature 0.8, top_p 0.9, repeat penalty 1.05, thinking off, and 96-token output cap. Each model was loaded once, then its exact generated replies were appended to the shared message history and resent on the next turn. The model remained resident during turns 1–4 and was unloaded after turn 5. The next model did not start until the previous one was unloaded.

The earlier v1 diagnostic run used a speaker-prefixed assistant transcript and a 64-token cap. That caused repeated speaker labels and one truncated reply; v1 is preserved in the raw data but is **not used for the quality scores below**. V2 removes those prefixes, tells the model to output spoken words only, and uses a 96-token cap.

## Paired transcripts

### Nemotron 3.5 Bolt E4B

1. **Freya:** “A monthly repair day sounds like a really practical way to help the community. Is there anything specific they are hoping to learn from this first pilot?”
2. **Silmeria:** “Learning from it could help them decide on future scheduling, right? I wonder how many people actually showed up for the first session?”
3. **Lenneth:** “I'd guess turnout was pretty good since they managed to repair eight items already. But deciding on every Saturday seems like a big jump from just monthly.”
4. **Freya:** “It feels like more than just fixing things too; it builds a real connection among neighbours.”
5. **Silmeria:** “The initial pilot showed twelve items were brought in, but they haven't decided if it should happen every Saturday yet. What do you both think would be the biggest hurdle if they wanted to expand it?”

**Observation:** concise and sensible progression. The turnout comment is explicitly marked as a guess, not a sourced attendance claim. The final turn correctly preserves the distinction between 12 items brought in and the undecided expansion schedule, and asks a useful next question. The conversation is slightly less vivid but stays focused.

### Gemma 4 E4B

1. **Freya:** “A monthly Repair Saturday sounds like such a lovely initiative for the community centre. I wonder what kind of things people are most interested in having fixed?”
2. **Silmeria:** “I think focusing on lamps and small appliances might be where the initial interest lies, based on what we know so far. Lenneth, do you think knowing what items were brought in helps predict what people will want to bring next month?”
3. **Lenneth:** “Well, I wouldn't say we can predict much yet, though it's tempting to think so. It was only the first pilot, right? And I heard that eight of the twelve items brought in actually got repaired.”
4. **Freya:** “That successful repair rate is really encouraging, and it goes beyond just fixing things though. It seems like there's a real thread of resourcefulness building up in the neighbourhood with this.”
5. **Silmeria:** “It's great that they had that successful first run, but since the decision on expanding it isn't made yet, I wonder if they are gauging community interest beyond just the repairs themselves?”

**Observation:** smoother callbacks across turns 2–5. Turn 3 explicitly resists over-predicting from a single pilot and uses the 8-of-12 result accurately. Turn 4 builds on that fact and adds the neighbourhood angle. “Thread of resourcefulness” is slightly polished/abstract, and the initial suggestion about item interest is an inference rather than a supplied fact, but it is signalled as a thought rather than presented as data.

## Human qualitative variables

Scores are manual first-pass ratings (1 = weak, 5 = excellent), not model-generated judgements or statistically validated measurements.

| Variable | Weight | Nemotron | Gemma |
|---|---:|---:|---:|
| spoken_naturalness_grammar | 20% | 4.5 | 4.5 |
| turn_relevance | 15% | 4.0 | 4.5 |
| continuity_context_retention | 20% | 4.0 | 4.5 |
| research_grounding_uncertainty | 15% | 4.0 | 4.0 |
| contribution_variety | 10% | 4.0 | 4.0 |
| warmth_humour_social_presence | 10% | 3.0 | 3.5 |
| brevity_spoken_cadence | 10% | 5.0 | 4.5 |
| **Weighted quality score / 100** | **100%** | **82.0** | **85.5** |

Gemma leads by **3.5 points**. This is a narrow difference, below the five-point threshold for choosing a winner from one exchange.

## Factual integrity variables

| Variable | Nemotron | Gemma |
|---|---:|---:|
| unsupported confident claims | 0 | 0 |
| explicit/signalled speculation | 1 | 1 |
| contradictions against supplied notes | 0 | 0 |
| callback accuracy | Yes | Yes |
| major conversation breaks | 0 | 0 |
| output truncations | 0 | 0 |
| duplicate speaker labels | 0 | 0 |

Both models correctly used the pilot's 12 items brought in / 8 repaired facts and did not claim that weekly expansion had been approved. Nemotron's turnout assumption and Gemma's inference about what items might be most popular were both hedged rather than stated as confirmed data.

## Automatic performance variables

| Variable | Nemotron | Gemma |
|---|---:|---:|
| cold_load_seconds | 50.78 s | 46.90 s |
| aggregate_generation_tokens_per_second | 64.25 | 65.14 |
| mean_turn_generation_tokens_per_second | 64.93 | 65.88 |
| total_generation_seconds | 2.335 s | 3.117 s |
| total_prompt_eval_seconds | 1.329 s | 0.959 s |
| total_prompt_tokens_processed_across_requests | 2,707 | 2,819 |
| total_output_tokens | 150 | 203 |
| first_turn_prompt_tokens | 372 | 372 |
| last_turn_prompt_tokens | 709 | 764 |
| prompt_token_growth_first_to_last | 337 | 392 |
| model_resident_across_turns_1_to_4 | Yes | Yes |
| unloaded_after_turn_5 | Yes | Yes |

The aggregate generation rates differ by only 0.89 tokens/s (about 1.4%). Gemma's first model load was 3.88 seconds faster. Nemotron produced fewer tokens and therefore had a lower total generation time; its per-token generation rate is almost the same.

### GPU memory observation

The recorded first-turn snapshots showed about 6,760 MiB total GPU memory in use with Nemotron resident and about 5,969 MiB with Gemma resident. Idle usage immediately before the run was about 1,479 MiB. This suggests Gemma left roughly 0.8 GiB more headroom in this run, but these are single snapshots, not controlled peak-VRAM measurements; background GPU use can vary.

## Context and decision

The largest prompt evaluation was 764 tokens for Gemma and 709 for Nemotron, well below the configured 4,096-token context. 4K was ample for this short exchange. This does not establish capacity for a long live transcript or additional personality cards.

**Provisional read:** Gemma is slightly ahead on this conversation's natural turn linkage and warmth, while Nemotron is more concise. Their measured generation rates are effectively tied. Gemma also left more GPU headroom in this observation. The weighted quality gap is only 3.5 points, so do not lock the final model yet.

**Next comparison:** run one different five-turn scenario (e.g. a light disagreement or a topic transition driven by an uncertain research fact) with the same v2 method and settings. Combine the quality scores across scenarios, review any factual errors, and then make the base-model decision.