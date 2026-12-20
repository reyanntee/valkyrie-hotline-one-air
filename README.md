# Valkyrie Hotline — On Air

Local-first, conversation-driven AI podcast runtime for three distinct hosts: Freya, Silmeria, and Lenneth. The goal is natural, mature, grammatically correct short dialogue—not maximum reasoning or autonomous research.

## Current phase

The local three-container foundation and WebUI are running: the harness, Ollama inference server, and a CPU-only Pocket TTS preview sidecar. The two approved base-model candidates—Nemotron 3.5 Bolt E4B and Gemma 4 E4B—completed the fixed seven-case suite and two neutral five-turn shared-history scenarios. **Gemma 4 E4B (`gemma4:e4b`) is selected as the initial base model**; Nemotron remains installed as a fallback.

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

## Commentary pacing and rewrite experiments

The 32-word figure is an optional pacing reference, not a hard ceiling or pass/fail requirement. The product goal is quick, natural spoken exchanges; allow a longer reply when the thought needs it. Do not add a rewrite stage just to hit a fixed word count.

Two isolated same-model rewrite experiments were completed as diagnostics. Free-paraphrase v1 could add an unsupported detail. Extractive-only v2 prevented new/reordered words but still removed a distinct accessibility point from a Lenneth reply. Neither version is planned for mandatory runtime use. See `tests/rewrite_mechanism_scorecard_v1_v2.md` for the findings.

Next: audition Pocket TTS's three built-in voice samples and approve/adjust the voice mapping; review the persona cards; then build the shared conversation loop and lightweight Director. Pocket TTS already supports an isolated spoken-preview path, but full live Trio TTS waits for the text loop. Benchmark CosyVoice3 only if Pocket TTS lacks expressive range. Judge pacing by listening quality, first-audio latency, total turn latency and interruption behavior—not a strict word counter.

## TTS and natural voice overlap (reference-tested)

A read-only review of the older Project Freya / Valkyrie audio implementation found a useful reference design: one shared TTS engine with separate host voice profiles, plus a prebuffered browser mixer that permits up to two simultaneous speakers with per-host gain/pan and a limiter. Two isolated synthetic-PCM tests passed against that reference scheduler, including a headless-browser playback test. The incremental streaming path in that reference explicitly does not support overlap. These tests validate playback scheduling only; they do not mean multi-host overlap is integrated into On Air. A separate single-turn Pocket TTS preview now works locally, but the full live Trio remains unimplemented. See Sections 8B and 8D of [handover.md](./handover.md) for exact scope and results.

The intended On Air direction is occasional, Director-approved two-host overlap for natural interjections, with one active speaker as the default and a hard maximum of two. Keep the 32-word target optional and judge real pacing by listening quality.

## TTS direction and spoken preview

Pocket TTS 4.0.1 is now installed in an isolated CPU-only sidecar and powers a one-turn spoken-preview path in Live conversation. The built-in voice mapping is Freya/Anna, Silmeria/Eve and Lenneth/Marius; these are initial samples for user audition, not approved production voice choices. The sidecar uses PyTorch CPU wheels, is constrained to 2 CPUs / 2 GiB RAM, and has no GPU assignment. It currently loads the TTS model automatically at service startup; authoritative TTS Load/Unload controls in Runtime Control are still outstanding. A live Gemma-generated Freya turn was synthesized, stored beside its transcript, fetched as a valid WAV, played through the WebUI by a backend command, and its full-utterance caption cleared at natural playback end.

The backend development adapter can command the WebUI audio player and caption state (Play, Pause, Stop, Show/Hide caption) and observes actual playback/caption telemetry. The existing `POST /api/trio/stop` route also queues preview Stop when a development page is connected, while preserving the safe-state latch if no page is present. It is enabled in the local Compose environment only; it defaults off without `VALKYRIE_DEV_ADAPTER=true`. This is a preview/test control surface, not the Trio/Director runtime.

Pocket TTS is the first local preview candidate, not a locked production choice. Listen to the three samples and actual Freya turn for expressiveness, pronunciation, pacing and character fit. Benchmark Fun-CosyVoice3 0.5B separately if Pocket TTS lacks the needed expressive range; Qwen3-TTS 0.6B remains a secondary comparison. No GPU TTS model should be co-loaded with Gemma on the 8 GB card without a verified serialized lifecycle. See Section 8D of [handover.md](./handover.md) for local metrics, container details, control routes and observed results.

## Planned text polish

A minimal post-generation grammar/fluency stage remains planned. It must preserve meaning, facts, host tone, and approximate length; make no substantive additions; retain both raw and polished text; and fail open to the original output. Do not add a second resident model on the 8 GB GPU.

Local WebUI: http://127.0.0.1:18780  
Local Ollama API: http://127.0.0.1:11435

## Important status distinction

The WebUI includes Overview, Live conversation, Model Lab, Episode topic, and Runtime control. Topic persistence, the Director input inbox, Stop Trio safe-state latch, and authoritative inference-model load/unload controls are implemented. Model switching unloads the prior model first; Model Lab unloads any resident inference model before its test and verifies it is unloaded afterward. Model Lab and lifecycle operations are serialized, and actual Ollama loaded state is verified. The shared conversation core, active Director, Trio Start and live persona-card loading remain future work. Pocket TTS is available for the isolated single-turn spoken preview only; full live-Trio TTS integration, word-timed captions and multi-host overlap are not implemented.

## Handoff and development workflow

**[Read handover.md](./handover.md)** for the complete current implementation state, local deployment details, tested model outputs and metrics, known limitations, next tasks, and a short prompt for continuing in a new chat.

`handover.md` is the single source of truth for session handoffs. Update or replace it at the end of every work session so a new chat needs only a short prompt pointing to that file.

All implementation follows:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

Keep the deployment modular and local-first. Do not disturb other Docker projects, do not commit model weights or runtime data, and do not add unnecessary queues, brokers, vector databases, or agent frameworks.
