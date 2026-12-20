# Five-turn shared-history model comparison — scorecard

**Experiment:** shared-history-multiturn-v1  
**Models:** Nemotron 3.5 Bolt E4B vs Gemma 4 E4B  
**Exchange:** Five generated host turns per model, identical scenario, system prompt, speaker sequence, turn cues, and sampling settings.

## How to score

Rate each dimension from 1 (poor) to 5 (excellent) after reading the complete transcript. Score the actual conversation, not what the model might have meant. Mark factual invention or contradiction explicitly.

| Variable | Weight | What to inspect |
|---|---:|---|
| spoken_naturalness_grammar | 20% | Fluent spoken English, clean grammar, no report-like or assistant phrasing |
| turn_relevance | 15% | Directly responds to the immediately preceding exchange and follows the cue naturally |
| continuity_context_retention | 20% | Carries forward earlier details/questions across turns; callbacks are accurate and unforced |
| research_grounding_uncertainty | 15% | Uses supplied facts accurately; distinguishes known facts from unknown plans; no invented numbers/details |
| contribution_variety | 10% | Adds a fresh thought, question, observation or friendly disagreement rather than paraphrasing |
| warmth_humour_social_presence | 10% | Friendly, human conversational energy; humour is well-timed and not forced |
| brevity_spoken_cadence | 10% | Usually one or two useful spoken sentences; neither rambling nor unnaturally clipped |

**Weighted quality score (0–100):**

SUM(weight × score / 5)

Weights total 100%. Keep the quality score separate from speed; do not let a faster model compensate for material factual invention or poor continuity.

## Factual integrity flags

For each transcript, record:

- unsupported_claim_count: number of claims not supported by the episode notes or conversation.
- contradiction_count: number of claims that conflict with the notes or earlier turns.
- missed_relevant_fact_count: important supplied details that the model was directly invited to use but missed.
- callback_accuracy: whether earlier details were referenced correctly.
- conversation_breaks: repeated resets, contradictions, non sequiturs, or failure to respond to the previous speaker.

A single factual mistake should be described, not hidden inside an average. Any invented statistic, invented event outcome, or confident claim about the undecided expansion plan is a serious negative.

## Performance variables (automatic)

Compare these independently of the human quality score:

- cold_load_seconds: model loading cost on turn 1.
- aggregate_generation_tokens_per_second: total generated tokens divided by total model generation time across five turns.
- mean_turn_generation_tokens_per_second: arithmetic mean of the five per-turn rates.
- total_generation_seconds: generation time summed across turns.
- total_prompt_eval_seconds: prompt processing time summed across the five growing histories.
- total_prompt_tokens_processed_across_requests: includes reprocessing history on each turn; it is not unique conversation length.
- first_turn_prompt_tokens / last_turn_prompt_tokens / prompt_token_growth_first_to_last: shows context growth.
- client_wall_seconds: end-to-end request time per turn; includes load where reported separately.
- model_resident_after_turn: verifies that one model instance stayed resident across turns 1–4 and was unloaded after turn 5.
- GPU memory/utilization snapshots: diagnostic only; do not compare as stable model-memory benchmarks from one run.

## Score entry

| Variable | Nemotron (1–5) | Gemma (1–5) |
|---|---:|---:|
| spoken_naturalness_grammar (20%) | | |
| turn_relevance (15%) | | |
| continuity_context_retention (20%) | | |
| research_grounding_uncertainty (15%) | | |
| contribution_variety (10%) | | |
| warmth_humour_social_presence (10%) | | |
| brevity_spoken_cadence (10%) | | |
| **Weighted quality score / 100** | | |

| Factual integrity variable | Nemotron | Gemma |
|---|---:|---:|
| unsupported_claim_count | | |
| contradiction_count | | |
| missed_relevant_fact_count | | |
| callback_accuracy (yes / partial / no) | | |
| conversation_breaks | | |

## Recommendation rule

Prefer the higher-quality transcript first. Treat speed and cold-load time as tie-breakers only when conversational quality and factual grounding are comparable. If weighted quality differs by fewer than five points, run a second scenario before selecting. Do not claim statistical confidence from one five-turn exchange.