# Valkyrie Hotline — On Air

Local-first, conversation-driven AI podcast runtime for three distinct hosts: Freya, Silmeria, and Lenneth. The goal is natural, mature, grammatically correct short dialogue—not maximum reasoning or autonomous research.

## Recreate this deployment

See [REPRODUCE.md](REPRODUCE.md) for the tested Docker setup, pinned dependencies, exact model download sources and tags, recorded model digests, generation settings, TTS voice mapping, rebuild commands and verification steps. Model weights and local runtime data are deliberately excluded from Git.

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

Next: listen to the On-air audio queue and assess the new Jane/Eve/Mary voice map, its General American accent direction, perceived clarity and automatic turn transitions. The shared conversation loop, continuous topic Director, local audience-event queue, Trio Start/Stop and one-turn-ahead text/TTS pipeline remain deployed. A spoken-delivery pass now favours direct openings, short clauses, everyday English and distinct host perspectives while avoiding repeated filler and abstract wording. A fresh three-turn live audition completed and all three WAVs validated. Pocket TTS and the current voices remain audition choices, not production-approved profiles. Review persona cards v1–v3 before approving production host profiles, and add authoritative TTS Load/Unload controls to Runtime Control. Judge pacing by listening quality and turn flow, not a strict word counter.

## TTS and continuous playback architecture (reference audit)

The current read-only reference audit separates two concerns: HERDR supplies bounded group-history and verified audience-event coordination, while Project Freya supplies first-PCM TTS streaming through a bounded, cancellable producer queue into one outbound audio player. Its GroupVoiceQueue is for incoming participant speech/ASR ordering, not host-to-host podcast mixing. On Air reuses the relevant coordination and buffering ideas without deploying HERDR, duplicating its inference queue, or adding Project Freya's CUDA Qwen TTS model beside Gemma on the 8 GB GPU. See Section 8F of [handover.md](./handover.md) for the source audit and exact current implementation.

The intended On Air direction is continuous sequential podcast conversation with no deliberate pause between host turns; one host speaks at a time. The Director prepares the next host's text while the current host's CPU TTS synthesis runs, and the WebUI preloads full WAVs in one auto-advancing player after the initial user Play gesture. Audience questions, donations, Super Chats and raids take priority at the next host-turn boundary. This is a look-ahead/prebuffer strategy, not two-host overlap or true chunk-streamed audio. Browser-level gapless playback still needs user listening acceptance.

## TTS direction and live Trio audition

Pocket TTS 4.0.1 is installed in an isolated CPU-only sidecar and powers per-turn audio in the Trio runtime and single-turn preview. The current English audition map is Freya/Jane, Silmeria/Eve and Lenneth/Mary, provisionally chosen for a consistent General American direction; these remain audition presets, not production-approved character voices. The service now explicitly loads the English model. A conservative speech-clarity-v1 pass removes low-frequency rumble, adds a restrained presence lift and levels peaks. The sidecar uses PyTorch CPU wheels, is constrained to 2 CPUs / 2 GiB RAM, and has no GPU assignment. It auto-loads its model at service startup; authoritative TTS Load/Unload controls in Runtime Control are still outstanding.

The new Director look-ahead pipeline generates the next host's text while the current CPU TTS synthesis runs, while keeping TTS single-flight and the selected Gemma model as the only GPU model. The WebUI now has one on-air audio queue that preloads full WAVs and advances automatically after an initial user Play gesture. This reduces dead air but is not the Project Freya first-PCM streaming implementation; actual gapless browser playback and subjective clarity still need user audition. Three more live turns were deployed and synthesized after the change; see Section 8F of [handover.md](./handover.md) for measured timings and deployment hashes.

The backend development adapter still exposes Play, Pause, Stop and caption controls for archived turn cards. The existing `POST /api/trio/stop` route queues Stop when a development page is connected, while preserving the safe-state latch if no page is present. It is enabled in the local Compose environment only; it defaults off without `VALKYRIE_DEV_ADAPTER=true`. A fresh browser page requires a user gesture before the on-air queue can begin.

Pocket TTS remains an audition engine, not a locked production choice. Listen to all three host voices for expressiveness, pronunciation, clarity, pacing and character fit. Do not add a CUDA TTS model alongside Gemma on the 8 GB card without a verified serialized lifecycle.

## Planned text polish

A minimal post-generation grammar/fluency stage remains planned. It must preserve meaning, facts, host tone, and approximate length; make no substantive additions; retain both raw and polished text; and fail open to the original output. Do not add a second resident model on the 8 GB GPU.

Local WebUI: http://127.0.0.1:18780  
Local Ollama API: http://127.0.0.1:11435

## Important status distinction

The WebUI includes Overview, Live conversation, Model Lab, Episode topic and Runtime control. Topic persistence, Director inbox, shared Trio transcript, continuous saved-topic routing, typed local audience events, Trio Start/Stop, per-host Gemma generation with one-turn TTS look-ahead, the auto-advancing on-air WAV queue, per-turn replay, Stop safe-state latch, and authoritative inference-model load/unload are implemented and live-tested. Only the event composer is local; Twitch/YouTube chat, donation, Super Chat and raid ingestion/moderation are not yet connected. Model switching unloads the prior model first; Model Lab and lifecycle operations are serialized, and actual Ollama state is verified. Persona drafts v1–v3 remain unapproved and are not loaded. TTS model Load/Unload controls, true first-PCM streaming, word-timed captions, and immediate abort of an in-flight Ollama request remain future work; Stop currently prevents further host turns at the next boundary and stops browser audio when a connected page accepts the command.

## Handoff and development workflow

**[Read handover.md](./handover.md)** for the complete current implementation state, local deployment details, tested model outputs and metrics, known limitations, next tasks, and a short prompt for continuing in a new chat.

`handover.md` is the single source of truth for session handoffs. Update or replace it at the end of every work session so a new chat needs only a short prompt pointing to that file.

All implementation follows:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

Keep the deployment modular and local-first. Do not disturb other Docker projects, do not commit model weights or runtime data, and do not add unnecessary queues, brokers, vector databases, or agent frameworks.

## Latest spoken-delivery audition (2026-12-21)

A controlled live exchange completed Freya/Jane → Silmeria/Eve → Lenneth/Mary. The three replies were 28, 34 and 30 words. Inference wall times were 46.33 s (cold Gemma load), 1.47 s and 1.71 s. Pocket TTS synthesis took 8.685 s, 8.205 s and 8.324 s for 9.36 s, 11.04 s and 10.64 s of audio; first-audio timings were 819 ms, 178 ms and 121 ms. Each WAV was served successfully and validated as RIFF/WAVE. The deployment explicitly loads the English TTS model, uses a crisp spoken-delivery prompt and keeps the existing one-turn-ahead pipeline. Python compilation, Docker Compose validation and all **47/47** tests passed. Only the harness and Pocket TTS sidecar were rebuilt; Ollama and unrelated containers were left untouched. Gemma is explicitly unloaded, Trio/Director remain stopped, and Pocket TTS is ready. User listening for accent, character fit, clarity and actual gapless transitions is still required before production approval. See Section 8H of [handover.md](./handover.md).