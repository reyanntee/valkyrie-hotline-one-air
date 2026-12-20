# Persona-guided five-turn shared-history test v4 — scorecard

**Date:** 2026-12-20  
**Experiment:** persona-shared-history-multiturn-v4  
**Model:** Gemma 4 E4B (`gemma4:e4b`)  
**Successful generations:** 5  
**Speaker sequence:** Freya → Silmeria → Lenneth → Freya → Silmeria  
**Persona set:** `personas/host_personas_v1.json` — draft for On Air testing, not yet user-approved as final.

## Source and adaptation

The draft cards were adapted from the original Valkyrie Hotline project's explicit `team_personas.py` definitions, with the original Silmeria and Lenneth `profile.json` speech-style fields used as supporting guidance.

- **Freya:** charismatic, cosmopolitan strategist; poised, sharp, decisive, thoughtful and warmly attentive; controlled wit; wider cultural and strategic lens.
- **Silmeria:** dignified, discerning, wry, strategic and pragmatic; understated sophistication; analytical, humorously direct and practical about trade-offs.
- **Lenneth:** composed, compassionate, principled, thoughtful and observant; calm, measured warmth; heritage, human impact and practical moral nuance.

Only explicit public persona/speech guidance was used. No private journals, memory databases, relationship memories or owner-specific personal data were used. Interests are optional conversational angles, not mandatory topics. Valkyrie Profile inspirations are tonal only; the cards do not impersonate the original fictional characters.

## Method

The runner switched the system identity to the active speaker's card before each generation. The other persona cards were not injected for that turn. The previous generated reply remained in the full shared history as an unlabelled assistant message. Speaker identity was kept separately in the test record.

**Settings:** 4,096 context; batch 64; output cap 96 tokens; temperature 0.8; top_p 0.9; repeat_penalty 1.05; thinking disabled. Gemma remained resident during turns 1–4 and unloaded after turn 5. No TTS was started.

This is a persona-guided Gemma test, not another base-model comparison. The prior neutral-baseline tests used the same model settings and shared-history method, but persona adherence is scored separately here.

## Transcript

### Freya — turn 1

> It's fascinating that they are looking at repurposing that old station; it really speaks to how cities try to weave history into modern functionality. I wonder how successfully they can balance preserving that protected exterior with creating something truly dynamic inside.

**Read:** Good match for Freya's wider, cosmopolitan lens. It identifies the central strategic tension without repeating every statistic. Slightly formal for relaxed spoken dialogue.

### Silmeria — turn 2

> Balancing preservation with dynamism is always the tightrope walk of adaptive reuse, isn't it? I do hope they consider how those structural limitations might influence the flow between, say, an artist workshop and a more public-facing café space.

**Read:** Most clearly distinct voice in the exchange: analytical, practical, precise, with a restrained wry phrase. The concrete movement between workshop and café shows the design/trade-off perspective. “Adaptive reuse” is a little specialist for casual delivery.

### Lenneth — turn 3

> It feels important that whatever they decide honors the spirit of what that station represented to Harborview before; the physical structure carries so much local memory. It’s a delicate act to ensure the new life truly serves the community's deep need for shared cultural space.

**Read:** Calm, compassionate, heritage-oriented and people-centered. This is recognizably Lenneth's intended perspective, but it leans too far into poetic abstraction. “What that station represented” and “the community's deep need” are interpretive assumptions, not facts supplied by the brief. The survey showed stated preferences; it did not establish a shared emotional meaning or a “deep need.”

### Freya — turn 4

> The idea of a civic hub in a historic shell taps into a global trend where infrastructure becomes experiential rather than purely utilitarian. Successfully integrating that local memory with contemporary artistic output could really redefine the neighborhood's cultural identity.

**Read:** A strong callback and clearly Freya's wider cultural/strategic framing. However, “a global trend” is stated as a fact without supporting research in the episode notes. The second sentence is polished but rather abstract for a short spoken turn.

### Silmeria — turn 5

> That focus on how the space *works* is key; if the flow between those different functions isn't intuitive, the best artistic vision will fall flat. Since we don't have a selected plan yet, I suppose the next critical point to watch for will be how they address the accessibility design review.

**Read:** Good callback to her earlier circulation/flow point, with a pragmatic close that identifies the pending accessibility review. The plan is correctly described as unselected. The literal Markdown emphasis around “works” is a presentation artifact that should be stripped before speech/TTS.

## Quality score

Manual ratings use the same seven dimensions as the earlier base-model tests.

| Variable | Weight | Score (1–5) | Observation |
|---|---:|---:|---|
| spoken_naturalness_grammar | 20% | 3.5 | Grammatically sound, but formal, abstract and somewhat long for casual speech. |
| turn_relevance | 15% | 4.5 | Each speaker responds to the actual previous contribution and follows the cue. |
| continuity_context_retention | 20% | 4.5 | Strong callbacks: preservation/functionality, flow between spaces, local memory and the accessibility review. |
| research_grounding_uncertainty | 15% | 3.5 | No fabricated numbers or approvals, but “global trend” and “deep need” overstate what the brief establishes. |
| contribution_variety | 10% | 4.0 | The speakers add different lenses: strategy, practical design, then heritage/community. |
| warmth_humour_social_presence | 10% | 3.5 | Warm and thoughtful, but little spontaneous humour or relaxed social energy. |
| brevity_spoken_cadence | 10% | 3.5 | All turns are two sentences, but each is more elaborate than the preferred concise spoken style. |
| **Weighted quality score / 100** | **100%** | **78.0** | |

Weighted arithmetic: 14 + 13.5 + 18 + 10.5 + 8 + 7 + 7 = **78.0 / 100**.

## Persona adherence and differentiation

This is a separate manual assessment, not part of the 78.0 general quality score.

| Host | Persona adherence (1–5) | Evidence | Refinement needed |
|---|---:|---|---|
| Freya | 4.5 | Strategic/cosmopolitan framing, poised confidence, wider cultural implications. | Keep the wider lens, but avoid unsupported trend statements and consultant-like abstractions. |
| Silmeria | 4.5 | Practical trade-offs, space planning, precise callback, understated wit. | Keep the pragmatic directness; replace specialist wording when a simpler phrase works. |
| Lenneth | 4.0 | Calm, humane, heritage-focused and concerned with community benefit. | Retain compassion but ground emotional interpretations in the survey or phrase them explicitly as possibilities. |

**Overall persona differentiation: 4.3 / 5 (manual judgement).** The three voices do not sound identical in their choice of perspective. Silmeria is the clearest; Freya and Lenneth both drift toward elevated, abstract language, so their conversational cadence still needs more separation.

## Factual integrity

| Variable | Result |
|---|---:|
| Invented numeric facts | 0 |
| Contradictions against supplied notes | 0 |
| Unsupported / overstated interpretations | 2 |
| Invented budget, timetable, approval or selected plan | 0 |
| Missed cue detail | 1 |
| Major conversation breaks | 0 |
| Output truncations | 0 |
| Duplicate role labels | 0 |

The two interpretations to tighten are:
1. Lenneth's “the community's deep need” and assertion about what the station represented locally. The survey reports preferences, not an established shared emotional narrative.
2. Freya's “global trend” claim. No research source or trend evidence was supplied for that statement.

One cue detail not explicitly repeated by the final turn was that neither a budget nor an opening timetable had been approved. This was not contradicted; the final turn did preserve the unselected plan and pending accessibility review.

## Automatic performance variables

| Variable | Gemma 4 E4B |
|---|---:|
| Cold load | 50.91 s |
| Aggregate generation rate | 56.39 tokens/s |
| Mean per-turn generation rate | 56.36 tokens/s |
| Total generation time | 4.593 s |
| Total prompt-evaluation time | 4.178 s |
| Prompt tokens processed across five requests | 4,868 |
| Output tokens | 259 |
| First → final prompt tokens | 765 → 1,183 |
| Prompt growth | 418 tokens |
| Resident turns 1–4 | Yes |
| Unloaded after turn 5 | Yes |

The persona prompts increased the first prompt from the neutral tests' roughly 396-token range to 765 tokens, but the largest prompt was still only 1,183 tokens in the configured 4K context. Generation speed was lower than in the earlier neutral runs; this is one run with longer system instructions, not evidence of a regression in model capability.

## Recommendation from this test

**The persona structure is promising and worth keeping as a draft, but the cards need a light spoken-language pass before runtime adoption.**

Keep the distinctive perspective differences. Tighten the shared rhythm to everyday, conversational phrasing and shorter sentences. Add one explicit instruction that broad cultural or emotional interpretations must be framed as opinion or possibility unless the topic notes support them. Do not add forced catchphrases, accent instructions or mandatory interests.

Do not yet mark these cards as final. Review the draft with the user, then version the approved cards before wiring them into the live On Air context builder.

## QA and run observations

- Persona JSON and test fixture validated; all three speaker identities resolve to a card.
- Runner syntax check passed with `python -m py_compile tests/run_multiturn_comparison.py`.
- Fixture generation settings were checked equal to v3.
- Exactly five Gemma generations completed; no errors and no output truncations.
- Active system identity was switched per turn; shared history continued across all five turns.
- Gemma was resident for turns 1–4 and unloaded after turn 5.
- Results were written to `data/multiturn_v4_results_20261220.json` and `.csv`.
- Final safe state: harness ready, Trio and Director stopped, stop latch active, and Ollama model list empty.

[executed on device: DESKTOP-IR5M3D2 (2755f902-32ca-4029-a26a-5a0dbbc2ad35)]