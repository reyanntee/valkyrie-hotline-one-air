# Valkyrie Hotline — On Air

Local-first, conversation-driven AI podcast runtime for three distinct hosts: Freya, Silmeria, and Lenneth. The goal is natural, mature, grammatically correct short dialogue—not maximum reasoning or autonomous research.

## Current phase

The local two-container foundation and WebUI are running. The two approved base-model candidates—Nemotron 3.5 Bolt E4B and Gemma 4 E4B—completed the fixed seven-case suite and two neutral five-turn shared-history scenarios. **Gemma 4 E4B (`gemma4:e4b`) is selected as the initial base model**; Nemotron remains installed as a fallback.

Three persona-guided five-turn Gemma tests were also completed, adapting the original Valkyrie Hotline's explicit public persona/style guidance. Freya, Silmeria and Lenneth show different conversational priorities, but the three card versions remain drafts and are not integrated into the live runtime.

## Model comparison and selection

Across the two neutral five-turn scenarios, Gemma averaged 84.25/100 on the manual weighted conversation rubric; Nemotron averaged 82.50/100. The 1.75-point gap is modest, but Gemma showed stronger callbacks, continuity, and social warmth. Pooled generation rates were effectively tied (66.39 vs 65.66 tokens/s). Gemma's mean cold load was about 11.3 seconds faster, and its first-turn GPU snapshots showed roughly 0.7–0.8 GiB more headroom. These are short controlled comparisons, not statistical proof or a peak-memory benchmark.

## Persona-guided commentary refinement

The same five-turn Gemma scenario was used for three successive prompt/card passes:

| Pass | Persona set | Mean words per turn | Quality | Main result |
|---|---|---:|---:|---|
| v4 | v1 baseline | 42.8 | 78.0/100 | Distinct voices, but formal and abstract |
| v5 | v2 plain-language / evidence rules | 37.0 | Not separately scored | Shorter, but still above 32 words |
| v6 | v3 strict 32-word maximum | 34.8 | 77.0/100 | Only 2/5 turns met the requested maximum |

The voices remain distinct: Freya broadens the cultural/strategic view, Silmeria tests practical details, and Lenneth considers people and accessibility. Lenneth had the strongest grounded delivery in v6. Silmeria still used phrases such as “spatial choreography”; Freya drifted into abstract phrases such as “compelling public assets.”

The important finding is that prompt-only word limits are not reliably enforced by Gemma. More prescriptive text increased prompt size but did not ensure concise output. Review the three local drafts before production approval. See `tests/multiturn_scorecard_v6_persona.md` for the transcript, scoring and detailed assessment.

## Commentary rewrite experiment

A separate local experiment tested conditional same-model rewriting for replies above 32 words. Free-paraphrase v1 was rejected because it inserted an accessibility-review claim that was not in the original reply. Extractive-only v2 rejected new or reordered words and correctly failed open on one unsafe candidate, but it still removed a distinct accessibility point from a Lenneth reply. Across two five-turn source transcripts, v2 brought 9/10 final replies to 32 words or fewer, but one remained unchanged after fail-open.

**Neither version is approved for runtime use.** Lexical extractiveness is not enough to guarantee meaning coverage. The next step is a conservative meaning-preservation experiment across all three voices; when a safe concise version cannot be supported, preserve the original. See `tests/rewrite_mechanism_scorecard_v1_v2.md` for the transcripts, metrics and manual review. Persona cards remain unapproved drafts.

## Planned text polish

A minimal post-generation grammar/fluency stage remains planned. It must preserve meaning, facts, host tone, and approximate length; make no substantive additions; retain both raw and polished text; and fail open to the original output. Do not add a second resident model on the 8 GB GPU.

Local WebUI: http://127.0.0.1:18780  
Local Ollama API: http://127.0.0.1:11435

## Important status distinction

The WebUI includes Overview, Live conversation, Model Lab, Episode topic, and Runtime control. Topic persistence, the Director input inbox, and Stop Trio safe-state latch work. The shared conversation core, active Director, Trio Start, live persona-card loading, authoritative model lifecycle controls, TTS, and text polish are still future implementation work.

## Handoff and development workflow

**[Read handover.md](./handover.md)** for the complete current implementation state, local deployment details, tested model outputs and metrics, known limitations, next tasks, and a short prompt for continuing in a new chat.

`handover.md` is the single source of truth for session handoffs. Update or replace it at the end of every work session so a new chat needs only a short prompt pointing to that file.

All implementation follows:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

Keep the deployment modular and local-first. Do not disturb other Docker projects, do not commit model weights or runtime data, and do not add unnecessary queues, brokers, vector databases, or agent frameworks.

[executed on device: DESKTOP-IR5M3D2 (2755f902-32ca-4029-a26a-5a0dbbc2ad35)]