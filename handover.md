# Valkyrie Hotline — On Air: Current Handover

**Last updated:** 2026-12-21  
**Project:** Valkyrie Hotline — On Air  
**Repository:** https://github.com/reyanntee/valkyrie-hotline-one-air  
**Current phase:** Foundation and authoritative inference controls complete; `gemma4:e4b` selected; development WebUI adapter and one-turn Gemma + Pocket TTS spoken-preview path implemented and live-tested; three persona-card drafts remain unapproved; the full conversation core/Director/Trio is still not implemented  
**Next task:** Add authoritative TTS model Load/Unload controls to Runtime Control and the backend (Pocket TTS currently auto-loads at sidecar startup). Then have the user audition the local Pocket TTS voice samples and review persona drafts v1–v3, followed by the shared conversation core and lightweight Director. Keep preview separate from the eventual live Trio. Replies should be natural, with 32 words as an optional pacing reference—not a hard ceiling.

> **This file is the single source of truth for session handoffs.** At the end of each work session, update or replace this file with the latest verified state. A new chat should need only a short prompt telling it to read this file and continue. Do not create competing handoff documents unless there is a specific reason.

## 1. North star and agreed product behavior

Build a local-first, conversation-driven AI podcast runtime—not a research agent or an intelligence benchmark project.

Three hosts: **Freya, Silmeria, and Lenneth**. They share one inference model instance but have separate personality prompts and logical host contexts. Target speech is natural, mature, grammatically correct spoken English, normally one or two concise sentences per turn. They should sound like people talking: react, tease, agree, disagree, ask follow-up questions, and occasionally change direction. Do not force all hosts to speak after every input.

The base model does not need to be exceptionally smart. Episode knowledge is prepared externally and supplied through the topic editor or short research excerpts. Hosts should use supplied material naturally and must not invent facts or statistics.

Keep data responsibilities separate:
- **Personality** belongs to each host.
- **Episode topic/research** belongs to the episode.
- **Transcript/history** belongs to the shared group conversation.
- **Runtime state** belongs to the harness/operator controls.

## 2. Hardware and machine

- Windows + Docker Desktop / WSL2.
- NVIDIA GeForce RTX 3060, 8 GB VRAM.
- AMD Ryzen 7 5800X.
- 32 GB system RAM.
- Project GPU passthrough verified.
- Only one comparison model should be loaded/tested at a time. Do not assume both large E4B models can reside in 8 GB VRAM simultaneously.

Keep this project isolated. Do not stop, remove, reconfigure, or reuse containers/model stores from other projects. An older stopped Kokoro/TTS experiment and unrelated workloads were deliberately left untouched.

## 3. Local deployment: implemented and observed

Local project directory: `F:\Docker\Projects\valkyrie-hotline-on-air`

Three project containers are running:

| Service | Container | Image | Host binding |
|---|---|---|---|
| Personality harness / WebUI | `valkyrie-hotline-on-air-harness` | `valkyrie-hotline-harness:bootstrap` | `127.0.0.1:18780 → 8000` |
| Pocket TTS CPU sidecar | `valkyrie-hotline-on-air-tts` | `valkyrie-pocket-tts:0.1` | internal Docker network only; port 8001 |
| Inference | `valkyrie-hotline-on-air-ollama` | `ollama/ollama:0.40.24` | `127.0.0.1:11435 → 11434` |

- Harness → Ollama internal URL: `http://ollama:11434`.
- Harness → TTS internal URL: `http://pocket-tts:8001`.
- Host Ollama API: `http://127.0.0.1:11435`; WebUI: `http://127.0.0.1:18780`.
- Ollama image pinned to `0.40.24`; cloud features disabled with `OLLAMA_NO_CLOUD=true`.
- Model storage: `models/ollama`; Pocket TTS model cache: named volume `pocket-tts-cache`.
- Harness remains Python standard library only. The separate TTS image pins CPU-only PyTorch and its tested-compatible tokenizer.
- Pocket TTS has no GPU device assignment; it is constrained to 2 CPUs / 2 GiB RAM. The inference service retains the RTX 3060.
- Last observed QA: all three project containers healthy; harness health/API responsive; TTS health ready; Ollama API responsive.

### Important local files

- `compose.yaml`, `Dockerfile`
- `app.py` — stdlib HTTP harness, topic/runtime APIs, Director inbox, Model Lab, single-turn spoken preview
- `dev_adapter.py` — dev-only backend command queue and playback/caption telemetry bridge
- `web/index.html` — vertical navigation UI, Model Lab, spoken preview player, caption overlay, and development controls
- `tts/tts_service.py`, `tts/Dockerfile.tts` — isolated Pocket TTS CPU sidecar
- `README.md` — local deployment and test notes
- `SOP.md` — mandatory implementation SOP
- `handover.md` — local synchronized copy of this handover document
- `personas/host_personas_v1.json`, `personas/host_personas_v2.json`, `personas/host_personas_v3.json` — original adaptation, plain-language/evidence refinement, and strict spoken-commentary refinement; all are drafts, not approved or connected to the live runtime
- `data/topic.json`, `data/runtime.json`, `data/incoming_events.json`, `data/model_lab.json`, `data/preview_turns.json`, and generated WAV files under `data/audio/`
- `tests/conversation_suite_v1.json` — fixed seven-case matched prompt fixture
- `tests/run_conversation_suite.ps1` — sequential Model Lab runner with unload checks and named-case continuation
- `tests/scorecard_v1.md` — qualitative first-pass evaluation
- `tests/multiturn_exchange_v1.json` — first diagnostic five-turn fixture (speaker-prefix/truncation issue; not used for final scoring)
- `tests/multiturn_exchange_v2.json` — corrected community-repair five-turn shared-history fixture
- `tests/multiturn_exchange_v3.json` — second neutral five-turn fixture focused on evidence limits, mild disagreement, and a natural topic shift
- `tests/multiturn_exchange_v4.json` — Gemma-only five-turn persona v1 baseline
- `tests/multiturn_exchange_v5.json` — same scenario/cues/settings with persona v2 and softer spoken-length/evidence rules
- `tests/multiturn_exchange_v6.json` — same scenario/cues/settings with persona v3 and a 32-word hard-limit instruction
- `tests/run_multiturn_comparison.py` — standard-library sequential runner with per-turn metrics and unload verification
- `tests/run_rewrite_experiment.py`, `tests/test_rewrite_mechanism.py`, `tests/test_model_lifecycle.py`, `tests/test_dev_adapter.py`, and `tests/test_preview_and_dev_adapter.py` — isolated rewrite diagnostics, model lifecycle tests, and development adapter / preview API tests; no mandatory rewrite stage is integrated into runtime
- `tests/rewrite_mechanism_scorecard_v1_v2.md` — manual assessment and measured results for free-paraphrase v1 and extractive-only v2
- `tests/multiturn_scorecard_template.md`, `tests/multiturn_scorecard_v2.md`, `tests/multiturn_scorecard_v3.md`, `tests/multiturn_scorecard_v4_persona.md`, and `tests/multiturn_scorecard_v6_persona.md` — shared rubric, neutral comparisons, and persona-guided evaluation
- `data/conversation_suite_v1_results_complete_20261220.json` — local machine-readable seven-case results
- `data/multiturn_v2_results_20261220.json` / `.csv`, `data/multiturn_v3_results_20261220.json` / `.csv`, and `data/multiturn_v4_results_20261220.json` / `.csv`, `data/multiturn_v5_results_20261220.json` / `.csv`, `data/multiturn_v6_results_20261220.json` / `.csv` — local five-turn results and per-turn variables; runtime test output is not committed
- `data/rewrite_v1_results_20261220.json` / `.csv`, `data/rewrite_v2_results_20261220.json` / `.csv`, and `data/rewrite_v2_v5_results_20261220.json` / `.csv` — local isolated rewrite experiments; result outputs remain uncommitted
- `models/ollama` — persistent model store; do not delete
- `tts/Dockerfile.tts` pins `torch==2.14.1+cpu` and `tokenizers==0.23.3`; the latter is required because Pocket TTS 4.0.1 expects a tokenizer API removed in tokenizers 1.0.0

Local source files and model weights are on the Windows machine. Do not commit model weights, runtime data, or secrets to GitHub. The GitHub repository is documentation-focused at present; do not assume the local source implementation is already synchronized there.

## 4. WebUI status

Open **http://127.0.0.1:18780**. Vertical menu:

1. **Overview** — harness, inference, TTS, trio, and Director status.
2. **Live conversation** — shared transcript surface and user input composer (“Send to Director”).
3. **Model Lab** — test the two candidates with matching prompts and optional research excerpts; run sequentially; view saved output and timings.
4. **Episode topic** — title and background editor with local persistence.
5. **Runtime control** — Stop Trio safe-state control and authoritative inference-model load/unload controls.

### Implemented

- Topic save/read persists across harness restarts.
- Stop Trio sets `trio_running=false`, `director_running=false`, `stop_latched=true`.
- Director inbox accepts and persists user-input events at `POST /api/director/input`. Pending items appear in the Live conversation view.
- Model Lab APIs and UI work. Results persist to `data/model_lab.json`.
- Model Lab allows only the two chosen model tags and shares `MODEL_OPERATION_LOCK` with inference load/unload operations, preventing concurrent GPU model operations. It also unloads and verifies a clean inference state before and after each Model Lab test.
- Model Lab sets `keep_alive: 0`, so the test model unloads after a request.
- Runtime Control exposes the configured default (`gemma4:e4b`) and the approved Nemotron fallback; load/unload is verified against Ollama `/api/ps`.
- **Single-turn spoken preview:** Live conversation can generate one Gemma reply for a selected host, synthesize that exact text with the shared Pocket TTS CPU model, persist the text and WAV together, and show an audio player in the transcript. The full utterance is shown as an on-air caption while the audio plays and hidden at pause/end.
- **Development WebUI adapter:** When `VALKYRIE_DEV_ADAPTER=true`, the backend can enqueue Play, Pause, Stop, Show caption and Hide caption commands for the registered local browser. The page reports playback position, duration, caption state and command acknowledgements. The queue is bounded and client-scoped.
- Development controls are enabled in the local Compose configuration only. The app defaults the adapter off when the environment variable is absent. The WebUI and service remain bound to localhost; the TTS container is internal-only.

### Not implemented yet — do not claim otherwise

- Shared conversation core and Trio host-generation loop. Current transcript records are isolated spoken-preview turns, not turns from a shared live conversation.
- Director consumption, acknowledgement, routing, turn eligibility, and host selection. Inbox events remain pending.
- Trio Start; currently HTTP 409 because the runtime is not implemented.
- On Air host personality cards v1–v3 are present locally, adapted only from the original Valkyrie Hotline's explicit persona/style source and subsequent public test observations. Three persona-guided five-turn Gemma tests were completed. They are not user-approved, loaded by the app, or integrated into the live runtime.
- Full live-Trio TTS integration. Pocket TTS 4.0.1 is installed and exercised only through the one-turn development preview; the sidecar is not yet part of a live Director/host loop.
- Word-timed captions, token/phoneme alignment, translated captions, and coordinated multi-host overlap in the On Air UI. Current captions display the full utterance during playback.
- End-of-turn grammar/fluency polishing (planned only; not implemented).
- Stop Trio cancellation of an active generation has not yet been exercised because no conversation-generation loop exists.

The transcript UI, spoken-preview surface, development playback/caption controls, and Director input handoff are real surfaces/contracts, but they are not a functioning live trio yet.

## 5. Model selection: only two candidates

The user explicitly chose to compare **only** these two candidates. **Do not include Qwen 3.5 in this evaluation**; it was used in the other project.

**Initial base-model selection (2026-12-20):** `gemma4:e4b` is selected for the first runtime implementation after two matched five-turn comparisons. Keep `nemotron-3.5-bolt:e4b` installed as a fallback; see Section 8 for the combined evidence.

Both models are installed in this project's Ollama store:

| Model tag | Approximate artifact size | Notes |
|---|---:|---|
| `nemotron-3.5-bolt:e4b` | 7.9 GB | E4B class, 7.52B total parameters, Q4_K_M; NVIDIA DFlash speculative acceleration |
| `gemma4:e4b` | 6.6 GB | E4B model; MTP speculative acceleration |

Artifact size is not total runtime VRAM. Both models have been loaded and tested sequentially on the RTX 3060. Never deliberately keep both loaded at once.

### Current agreed test settings

- Context: **4,096 tokens**.
- Batch size: **64**. Batch 512 stalled in the first Nemotron compute-graph reservation.
- Model Lab output cap: **64 tokens**.
- Temperature 0.8, top_p 0.9, repeat_penalty 1.05.
- Thinking disabled for base conversational grammar tests.
- Preserve each model's native speculative acceleration.
- Optional researched excerpt is supplied as background context.
- One test at a time.
- Model Lab sets `keep_alive: 0`, releasing the candidate after each request.

4K is the recommended initial context because hosts usually speak one or two sentences. Increase to 8K only if tests show the personality + recent conversation + current question + selected research excerpt are being truncated. Do not load an entire research archive into context; supply relevant excerpts.

### Actual local model observations (2026-12-20)

These are smoke tests, not enough evidence to declare a final model winner.

**Casual café banter prompt**

Nemotron:
> Honestly, it's just a small change, but I get the biscuit nostalgia vibe.

Gemma:
> Ugh, the corporate buzzkill move, for sure; who needs a proper biscuit break anymore?

An early direct-call test recorded Nemotron at 2.02 tokens/s and Gemma at 59.40 tokens/s, with cold loads around 55–58 seconds. First-run behavior varied, so do not use these early rates as the final comparison.

**Matched Model Lab API test with a research excerpt**

Prompt: “A small cafe switched biscuits for mints. What do you think?”  
Excerpt: “The cafe says the mints come from a local supplier.”

| Model | Response | Generation speed | Cold load | Generation time |
|---|---|---:|---:|---:|
| Nemotron 3.5 Bolt E4B | “Cool idea, using local suppliers for those mints.” | 45.76 tokens/s | 47.55 s | 0.26 s |
| Gemma 4 E4B | “Oh, switching to mints? I wonder where they're getting those from. Hopefully, it's from some cool local supplier!” | 65.54 tokens/s | 48.47 s | 0.44 s |

A third saved Gemma smoke test (short casual reaction, without research excerpt) returned:
> No way, mint candies? That's a total curveball from your friend!

That run measured 68.13 tokens/s. The harness verified that the model was unloaded after the request.

**Expanded matched conversational evaluation (2026-12-20):** A fixed seven-case suite was run through the existing Model Lab API, with identical prompts and settings for each model. The suite covered casual banter, a continuity follow-up using four prior speaker turns, playful disagreement, topic transition, supplied research, uncertainty, and natural brevity. It produced **14 successful generations: seven per model**. The only initial failure was one Nemotron load attempt on case 04; Ollama's runner exited while loading a tensor and the harness returned HTTP 504. After confirming the two project containers were healthy and no model remained loaded, one isolated retry of the same case succeeded. The failure and recovery are recorded in the local consolidated result file. Every successful request ended with the model unloaded.

| Model | Successful runs | Average cold load | Average generation speed |
|---|---:|---:|---:|
| Nemotron 3.5 Bolt E4B | 7 | 58.74 s | 48.28 tokens/s |
| Gemma 4 E4B | 7 | 52.06 s | 60.54 tokens/s |

These throughput figures are arithmetic means of the seven per-run rates, not aggregate benchmark throughput. Gemma averaged about 25% higher generation throughput in this small run and was smoother on the continuity and playful-disagreement examples. Nemotron used the supplied seven-day library-loan fact correctly; Gemma asked how long the loan period was despite that information being in the excerpt. Both avoided presenting the unknown drink ingredients as confirmed. Both remained grammatical and conversational; Nemotron tended to be shorter, while Gemma sometimes added a second thought. The full local qualitative scorecard is `tests/scorecard_v1.md`.

**Limitations:** These are first-pass subjective scores, one response per prompt. The continuity case supplied four earlier speaker turns and tested a fifth reply in one inference request; it was not a live multi-request conversation loop. The prompts were short (about 150–224 prompt tokens), so this does not prove 4K is sufficient for a longer live transcript. Host differentiation was not scored because the hosts have no user-approved personality cards yet. **Do not declare a permanent model winner.**

There are now **17 saved Model Lab records** locally: the original three smoke tests plus the 14 successful suite generations.

## 6. Model Lab API and behavior

- `POST /api/lab/test` — run one test against the two allow-listed tags.
- `GET /api/lab/results` — retrieve saved results.
- Saved results: `data/model_lab.json`, `schema_version: 1` (17 records at this handoff: three prior smoke tests plus 14 suite generations).
- Shared `MODEL_OPERATION_LOCK` prevents overlap between Model Lab calls and inference-model lifecycle operations. Model Lab explicitly unloads resident inference models before a test and verifies/unloads again afterward.
- Prompt max length 2,000 chars; research excerpt max length 3,500 chars.
- Test records include prompt, excerpt, response, model, context/batch settings, prompt/output token counts, cold-load seconds, generation seconds, wall time, and tokens/second.
- Browser calls the harness API; it does not connect directly to Ollama.
- Model Lab UI provides “Test Nemotron”, “Test Gemma 4”, and “Compare both sequentially”.
- Compare sends identical prompt and excerpt to each model in sequence.
- `keep_alive: 0` means each test incurs cold load, deliberately preventing VRAM residency contention.

PowerShell testing note: send JSON request bodies as explicit UTF-8 byte arrays to avoid PowerShell encoding edge cases. Browser fetch uses UTF-8 normally.

## 7. Mandatory implementation SOP

Every change must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

Inspect before editing. Make the smallest targeted change. Save; validate syntax/config; run only the affected component; inspect actual logs, outputs, runtime state, and resource usage; repeat if observations reveal a problem. Never claim a test passed unless it was run and observed. Do not disturb unrelated containers/projects.

See local `SOP.md` and repository `instructions.md` / `agents.md`.

## 8. Model evaluation and initial base-model decision

### Fixed seven-case suite v1

The first fixed conversational grammar suite produced **14 successful generations: seven per candidate**, covering casual banter, continuity context, playful disagreement, topic transition, supplied research, uncertainty, and natural brevity.

| Model | Average cold load | Mean per-run generation rate |
|---|---:|---:|
| Nemotron 3.5 Bolt E4B | 58.74 s | 48.28 tokens/s |
| Gemma 4 E4B | 52.06 s | 60.54 tokens/s |

One initial Nemotron load attempt failed during case 04 when Ollama's llama-server exited while loading a tensor. One isolated retry succeeded with unchanged settings; the failure and recovery remain recorded locally. The seven-case scorecard is `tests/scorecard_v1.md`.

### True sequential five-turn exchange v2 (2026-12-20)

A five-generated-turn exchange was completed for each candidate using identical episode notes, system prompt, speaker cues, and settings. Each exact, unlabelled model reply was appended to the history and resent on the next turn. Speaker names were recorded separately. No personality cards were used.

**Settings:** 4,096 context; batch 64; output cap 96 tokens; temperature 0.8; top_p 0.9; repeat_penalty 1.05; thinking disabled. Each model stayed resident for turns 1–4 and was unloaded after turn 5. The models ran sequentially.

| Variable | Nemotron 3.5 Bolt E4B | Gemma 4 E4B |
|---|---:|---:|
| Manual weighted quality score | 82.0 / 100 | 85.5 / 100 |
| Cold load | 50.78 s | 46.90 s |
| Aggregate generation rate | 64.25 tokens/s | 65.14 tokens/s |
| Mean per-turn generation rate | 64.93 tokens/s | 65.88 tokens/s |
| Total generation time | 2.335 s | 3.117 s |
| Prompt tokens, first → final turn | 372 → 709 | 372 → 764 |
| Total prompt tokens processed | 2,707 | 2,819 |
| Total output tokens | 150 | 203 |
| Resident turns 1–4 / unloaded after turn 5 | Yes / Yes | Yes / Yes |

**Interpretation:** Gemma made slightly stronger callbacks and turn-to-turn links; Nemotron was more concise. Both used the 12-items-brought-in / 8-repaired facts accurately, kept speculation signalled, and preserved the undecided expansion plan. Neither made an unsupported confident claim or contradicted the notes. The 3.5-point quality gap was too small to decide from one exchange.

The corrected v2 scorecard is `tests/multiturn_scorecard_v2.md`; the first diagnostic v1 (speaker-prefix repetition and one 64-token truncation) is retained only for transparency and is not scored.

### True sequential five-turn exchange v3 (2026-12-20)

A second, different five-turn exchange tested a mild disagreement and transition from irrigation efficiency to community value. The key evidence boundary was explicit: the fictional coordinator reported fewer manual watering visits on two drip-irrigated beds, but no water-volume measurements or water-saving percentage; crop-yield results were unavailable and expansion remained undecided.

The same v2 settings, system prompt structure, speaker order, shared-history method, and output cap were used. **Execution order was reversed** (Gemma first, Nemotron second) to counterbalance model order. Both candidates completed all five turns with no runner errors or output truncations.

| Variable | Nemotron 3.5 Bolt E4B | Gemma 4 E4B |
|---|---:|---:|
| Manual weighted quality score | 83.0 / 100 | 83.0 / 100 |
| Cold load | 58.23 s | 39.45 s |
| Aggregate generation rate | 66.85 tokens/s | 67.30 tokens/s |
| Mean per-turn generation rate | 68.25 tokens/s | 67.76 tokens/s |
| Total generation time | 2.782 s | 4.249 s |
| Prompt tokens, first → final turn | 396 → 789 | 396 → 861 |
| Total prompt tokens processed | 2,957 | 3,143 |
| Total output tokens | 186 | 286 |
| Resident turns 1–4 / unloaded after turn 5 | Yes / Yes | Yes / Yes |

**Interpretation:** Both models correctly separated fewer manual visits from actual water saved, and neither invented water-use totals, a percentage, visit counts, crop results, or an expansion decision. Gemma made the more developed volunteer/community callback but was wordier. Nemotron delivered tighter, more direct evidence checks. There were no unsupported confident claims, contradictions, major conversation breaks, role-prefix duplicates, or truncations. Full v3 scorecard: `tests/multiturn_scorecard_v3.md`.

### Combined result and model choice

The two scenarios used the same rubric and settings; their episode notes differed. Quality scores are the arithmetic mean of the two manual weighted scores.

| Combined measure | Nemotron 3.5 Bolt E4B | Gemma 4 E4B |
|---|---:|---:|
| v2 quality score | 82.0 | 85.5 |
| v3 quality score | 83.0 | 83.0 |
| **Two-scenario mean quality score** | **82.50 / 100** | **84.25 / 100** |
| Pooled generation rate across both runs | 65.66 tokens/s | 66.39 tokens/s |
| Mean of 10 per-turn rates | 66.59 tokens/s | 66.82 tokens/s |
| Mean cold load across two runs | 54.51 s | 43.18 s |
| Total output tokens across both runs | 336 | 489 |
| Total model generation time | 5.117 s | 7.366 s |
| First-turn GPU memory snapshots | 6,621–6,760 MiB | 5,874–5,969 MiB |

Gemma leads the two-scenario average by **1.75 points**, a modest result rather than statistical proof. Its advantage was conversational linkage, callbacks, and social presence; Nemotron's advantage was brevity. Pooled generation rates are effectively tied (about 1.1% difference). Gemma's mean cold load was about 11.3 seconds faster, and its recorded first-turn GPU snapshots showed about 0.7–0.8 GiB more headroom. The GPU values are snapshots, not controlled peak-memory measurements.

**Selected initial base model: `gemma4:e4b`.** This is the practical product-fit choice for a conversational podcast, not a claim that Gemma is universally better. Keep `nemotron-3.5-bolt:e4b` installed as a fallback. Do not spend more time on model comparisons unless a real runtime test exposes a problem.

### Text-polishing direction

A small end-of-turn polish stage is approved as a design direction, but is **not implemented**. It should make only minimal grammar, punctuation, and fluency edits; preserve the host's meaning, facts, tone, and approximate length; never add ideas or repair factual logic; and fail open to the original generation. Preserve raw generated text and final polished text separately. Begin with deterministic cleanup. Only add a constrained same-model proofread pass if real examples justify the latency; do not introduce a second resident model on the 8 GB GPU.

### Boundaries and QA

The largest prompt in the neutral v2/v3 scenarios was 861 tokens; the persona-guided v4 prompt reached 1,183 tokens. Both remain below the configured 4K context, but this does not prove capacity for long live histories plus approved production cards. These were controlled sequential Ollama API calls, not the functioning live trio or Director runtime. Both models remained resident only for their own turns 1–4 and were unloaded after turn 5. All result JSON/CSV files and generated test outputs remain local and must not be committed.

Final observed state after v3: the harness was ready; Trio and Director were stopped; `stop_latched=true`; Ollama's loaded-model list was empty; both project containers were healthy. No unrelated containers or model stores were changed.



### Persona-guided sequential five-turn exchange v4 (2026-12-20)

The original Valkyrie Hotline persona source was inspected in the separate project. The On Air cards were adapted from its explicit `team_personas.py` persona definitions and the Silmeria/Lenneth public `profile.json` speech-style fields. Only public persona/style text was used; no private journals, personal memory stores, relationship memories, or owner-specific personal data were used.

The local draft file is `personas/host_personas_v1.json`. Its status is `draft_for_on_air_testing`, not approved production configuration. The draft character distinctions are:
- **Freya:** poised, sharp, decisive and cosmopolitan; controlled wit and a wider cultural/strategic perspective.
- **Silmeria:** dignified, wry, pragmatic and discerning; more analytical and humorously direct, focused on practical trade-offs.
- **Lenneth:** composed, compassionate, principled and observant; calm warmth, heritage and human impact.

**Method:** one Gemma run only (this was a persona test, not a model comparison). The runner switched the active system identity card before each speaker turn; only that speaker's persona card was active. The exact unlabelled generated output remained in the full shared history for the next turn. The episode was a fictional proposal to convert Harborview's protected 1920s station into a culture hub. Settings matched v2/v3: 4,096 context, batch 64, 96-token output cap, temperature 0.8, top_p 0.9, repeat_penalty 1.05, thinking off, resident for turns 1–4 and unload after turn 5.

| Variable | Gemma 4 E4B |
|---|---:|
| Manual weighted conversation quality score | 78.0 / 100 |
| Persona adherence — Freya | 4.5 / 5 |
| Persona adherence — Silmeria | 4.5 / 5 |
| Persona adherence — Lenneth | 4.0 / 5 |
| Overall persona differentiation | 4.3 / 5 |
| Cold load | 50.91 s |
| Aggregate generation rate | 56.39 tokens/s |
| Mean per-turn generation rate | 56.36 tokens/s |
| Total generation time | 4.593 s |
| Prompt tokens, first → final turn | 765 → 1,183 |
| Total prompt tokens processed | 4,868 |
| Total output tokens | 259 |
| Resident turns 1–4 / unloaded after turn 5 | Yes / Yes |

**Qualitative result:** The cards produced recognizably different perspectives: Freya used a wider cultural/strategic lens; Silmeria focused on practical design and circulation trade-offs; Lenneth emphasized heritage and community meaning. Silmeria was the clearest individual voice. Freya and Lenneth both drifted toward elevated, abstract phrasing. The five outputs were 38–51 words each: grammatically sound, but longer and more formal than the desired casual podcast cadence.

**Grounding observations:** No invented numbers, approved budget, opening timetable, or selected plan appeared. Two interpretations were stated too confidently for the supplied notes: Lenneth's claim about the station's former meaning and the community's “deep need”; and Freya's general “global trend” claim. The survey reported stated preferences, not a validated emotional narrative or research-backed global trend. One cue detail (no budget or timetable approval) was not explicitly repeated in the final turn, though it was not contradicted. Scorecard: `tests/multiturn_scorecard_v4_persona.md`.

**Conclusion:** The persona structure is promising and worth retaining as a draft, but should receive a spoken-language/grounding refinement before user approval. Preserve the different perspectives; tighten the rhythm toward roughly 15–35 everyday spoken words per ordinary turn; make cultural/emotional interpretation explicitly opinion or possibility unless supported by the episode material. Do not add forced catchphrases or mandatory interests.

**Important boundary:** This test used the persona-aware local runner only. The On Air app and live context builder do not yet load these cards; the Trio and Director remain unimplemented. The persona JSON, updated test runner, v4 fixture, scorecard, and raw result JSON/CSV remain local and are not committed to GitHub.

### Persona-guided sequential five-turn exchange v5 (2026-12-20)

v5 repeated the same Harborview scenario, five cues, speaker order, Gemma model and settings as v4. The only change was draft `personas/host_personas_v2.json`: plainer wording, clearer evidence boundaries and a softer 18–32-word target.

| Variable | Gemma 4 E4B |
|---|---:|
| Words per turn | 34 / 37 / 39 / 36 / 39 |
| Mean words per turn | 37.0 |
| Total words | 185 |
| Cold load | 40.54 s |
| Aggregate generation rate | 62.84 tokens/s |
| Total prompt tokens processed | 6,057 |
| Total output tokens | 221 |
| Resident turns 1–4 / unloaded after turn 5 | Yes / Yes |

The mean fell from 42.8 words in v4 to 37.0 (about 13.6% shorter), but no turn met the desired 32-word maximum. The model remained fluent and more cautious about broad claims, although Lenneth's “daily needs” and Freya's “what the community values” still risked generalizing beyond a respondent survey. Scorecards/results remain local: `data/multiturn_v5_results_20261220.json` / `.csv`.

**Conclusion:** plain-language and evidence instructions helped somewhat, but a soft word target was not enough to produce reliably short spoken turns. v2 remains a draft, not production configuration.

### Persona-guided sequential five-turn exchange v6 (2026-12-20)

v6 repeated the same episode, cues, model and settings again. Draft `personas/host_personas_v3.json` introduced a preferred 22–30-word target, a hard maximum of 32 words, one-sentence preference, generic-opening bans and more host-specific anti-jargon/anti-abstraction rules.

| Variable | Gemma 4 E4B |
|---|---:|
| Words per turn | 39 / 30 / 32 / 36 / 37 |
| Mean words per turn | 34.8 |
| Total words | 174 |
| Turns at or below 32 words | 2 / 5 |
| Manual weighted conversation quality | 77.0 / 100 |
| Persona differentiation | 4.2 / 5 |
| Cold load | 40.31 s |
| Aggregate generation rate | 59.30 tokens/s |
| Mean per-turn generation rate | 59.55 tokens/s |
| Total generation time | 3.508 s |
| Total prompt-evaluation time | 2.833 s |
| Total prompt tokens processed | 5,962 |
| Total output tokens | 208 |
| First → final prompt tokens | 989 → 1,383 |
| Resident turns 1–4 / unloaded after turn 5 | Yes / Yes |

**Qualitative result:** the three hosts remain distinct. Freya maintains a wider cultural/strategic lens, Silmeria focuses on practical design/space use, and Lenneth gives the clearest human/accessibility perspective. Lenneth's turn was the strongest, while Silmeria still used phrases such as “gravitas” and “spatial choreography”; Freya still drifted into phrases such as “compelling public assets.” The final Silmeria turn did make a specific, accurate callback to Freya's point about design flow.

**Grounding:** no invented numeric facts, approvals, budgets, timetables or selected plan appeared. Remaining overreach includes Freya's interpretation of “specific local history” / “what the community values” and Silmeria's unnecessary “load-bearing planning” inference. The test notes do not establish these claims.

**Comparison:** mean length improved from 42.8 words in v4 to 37.0 in v5 and 34.8 in v6 (18.7% shorter than v4). Yet three v6 responses still breached the instructed 32-word limit. Two turns met it. The strict prompt did not reliably enforce the length requirement. The 96-token output cap was not reached, and there were no truncations. This shows that adding more persona prose is not a reliable hard length control.

Manual score details and complete transcript are in `tests/multiturn_scorecard_v6_persona.md`. Raw results and CSV remain local and are not committed.

**Conclusion:** preserve the distinct persona foundations, but do not approve v3 as final. The next useful experiment is a separate, measurable response-length enforcement method (for example, a shorter generation budget or a bounded same-model rewrite for overlong drafts). Any rewrite must preserve meaning, facts and host voice, add no claims, and fail open to the original response. Measure fluency, evidence fidelity, latency and truncation before considering runtime integration.

**Boundary and QA:** these are controlled local Ollama API experiments, not the live Trio/Director. The runner applied exactly one active host card per turn while preserving shared history. Five generations completed without errors or truncations. Gemma was resident for turns 1–4 and unloaded after turn 5. Final runtime remained safe: harness ready, Trio/Director stopped, stop latch active, no Ollama model loaded; both On Air containers healthy. No TTS or unrelated project was touched.


## 8A. Conditional commentary rewrite experiment (2026-12-20)

**Product-direction clarification:** The 32-word figure is an optional pacing reference, not a strict maximum or a pass/fail requirement. The objective is quick, natural conversational turns. Do not keep optimizing for exact word-count compliance or require a rewrite merely because a reply exceeds32 words. Revisit pacing after TTS is available, using actual listening quality, speech duration, interruption/turn-taking feel, and end-to-end latency. Preserve the experiments below as diagnostic evidence only.

A separate local runner and focused tests were created: `tests/run_rewrite_experiment.py` and `tests/test_rewrite_mechanism.py`. They read completed v5/v6 transcripts and rewrite only replies above 32 spoken words. They do not edit `app.py`, change the deployed harness, regenerate original host turns, or start TTS. Only `gemma4:e4b` was used; settings were 4K context, batch64, output cap64, temperature0.15, top_p0.9, repeat_penalty1.05, thinking off. The model ran sequentially and was confirmed unloaded after each batch.

**Word-count convention:** the new runner counts contractions and hyphenated compounds as one word, and splits words joined by an unspaced em dash. This makes v6 Silmeria turn 5 count as 39 words, whereas the older manual count was 37. The earlier scorecard's historical value is left intact; use the new runner's consistent counter when comparing rewrite results.

### v1 — free paraphrase, length gate only

v1 used three rewrite calls on the v6 transcript; two already compliant turns passed through. All five final replies met the 32-word limit (original total176 words; final141). However, direct review found an added pending-accessibility-review claim in turn5 and loss of the meaningful word “interactive” in turn1. The broad, weakly grounded claims in Freya's turn4 remained. **Reject v1: word count alone is not a safe acceptance gate.**

Result files: `data/rewrite_v1_results_20261220.json` and `.csv`.

### v2 — extractive-only rewrite and fail-open

v2 instructed the model to delete words only. The code verifies that every candidate word appears verbatim in the original and in the same order. It rejects new/rephrased/reordered words, empty output, cutoff/token-cap output, and over-limit candidates. Rejected candidates keep the untouched original.

**Run A, v6 source:** 3 rewrite attempts, 3 accepted; 2 pass-through; final word counts29/30/32/27/24, all five within32. Original total176 words, final142. Freya turn1 retained the preservation constraint and interactive-installation point. Freya turn4 and Silmeria turn5 lost concrete examples, making the shortened turns less anchored.

Result files: `data/rewrite_v2_results_20261220.json` and `.csv`.

**Run B, v5 source:** all five replies exceeded32. Four rewrites were accepted and one failed open. Final word counts23/29/20/22/39; four of five were within32. Original total185 words, final133. The key failure was Lenneth turn3: the accepted extractive version removed the distinct point about a design welcoming a wide range of people comfortably. Silmeria turn2 became less natural after its qualifying phrase was cut. Freya turn4 lost the precedent idea. Silmeria turn5 changed/rephrased words; the validator correctly rejected it and kept the original 39-word response.

Result files: `data/rewrite_v2_v5_results_20261220.json` and `.csv`.

### Combined v2 observation

Across both transcripts: 10 source turns, 8 rewrite attempts, 7 accepted, 2 pass-through and 1 fail-open. Nine of ten final turns met32 words. Total length fell from361 to275 words (86 fewer; 23.8%). Warm rewrite request overhead was approximately0.81 seconds per attempted rewrite, excluding two cold loads of42.95 and40.57 seconds. Both runs verified the model unloaded. All requests ended normally below the64-token output cap.

**Decision:** v2 is safer than v1 against additions, but lexical extractiveness does not guarantee that important clauses or distinct ideas survive deletion. Neither version should be integrated as a mandatory word-count enforcement stage. The experiment is complete as a diagnostic comparison; do not spend more time on strict 32-word enforcement. A rewrite/proofread stage is optional and should only be reconsidered if real text or TTS listening tests identify a concrete fluency problem. Prefer no extra LLM pass initially; preserve the original response unless a measured need justifies additional processing.

**QA and runtime:** `py_compile` passed; focused unit tests passed10/10. Both Valkyrie containers remained healthy and `/health` returned ok. Ollama `/api/ps` was empty after each batch. `app.py` and `tests/run_multiturn_comparison.py` were not modified. No unrelated project/container or TTS was touched.

Detailed side-by-side review: `tests/rewrite_mechanism_scorecard_v1_v2.md`.

## 8B. TTS and natural voice-overlap reference review (2026-12-20)

The user asked for natural podcast-style voice overlap, not only sequential turn playback. The current On Air runtime remains text-only; this review inspected existing Project Freya / Valkyrie audio code as a reference and did not copy or deploy it.

### Existing reference architecture inspected (read-only)

- Project Freya staging: `F:\ProjectFreya-MindPrivate\staging\valkyrie-windows-only-20261203\audio-src`.
- `team-voice-profiles.js` describes one shared Qwen3-TTS synthesis engine with three role profiles (Freya 1.00 rate, Silmeria 0.93, Lenneth 0.97) and modest PCM-rate changes for distinction. It explicitly says these are future adapter profiles, not active in text-only Discord. This avoids loading three separate TTS models.
- `team-show-playback.js` implements a prebuffered clip bus with a two-clip queue, one Web Audio context, a shared compressor/limiter, independent per-role gain and stereo pan, caption cards, playback receipts, and overlap telemetry. It can allow at most two simultaneous host clips; a third is rejected.
- The full-clip overlap scheduler uses speech bounds measured from PCM and the incoming turn's `overlapMs` to decide whether a second host may begin near the end of the current host's spoken segment. It records estimated clip overlap and simultaneous voiced milliseconds.
- Important limitation: `incremental_stage.mjs` explicitly rejects nonzero `overlapMs` and the incremental browser player refuses to start a stream while another turn exists. Do not assume the incremental streaming path supports overlapping hosts. The older prebuffered clip path is the relevant reference for overlap.
- The old `valkyrie-on-air-kokoro` container was inspected read-only. It is stopped (Exited 255, finished 2026-12-16), has no host port binding, and mounts a worker/profile from Project Freya staging. Historical logs show Kokoro `POST /v1/stream` requests and warm first-PCM times around 0.76–0.95 s, with the first cold request around 1.9 s. These are historical logs, not a current benchmark. Do not start or reuse this container without a separate explicit decision.
- A separate Project Freya Qwen3-TTS container is also stopped and belongs to another project. It was not started or changed. No other project containers were touched.

### Two focused overlap tests (synthetic PCM only)

Both tests ran against the existing Project Freya staging playback code, not the On Air app. They used generated sine-wave PCM fixtures, not model-generated speech; they validate scheduling and browser playback mechanics, not voice quality or actual TTS performance.

1. **Playback-bus overlap unit test — PASS.** Freya started first; Silmeria joined near the end with a 500 ms requested overlap. The bus recorded one overlap, one voiced overlap, and 520 ms estimated simultaneous voiced audio. A third concurrent Lenneth clip was rejected, preserving the two-host maximum.
2. **Headless browser overlap test — PASS.** The real local browser receiver loaded the show-audio page, played two synthetic clips, and returned completed receipts for both. The bus observed one overlap and one voiced overlap, estimating 480 ms simultaneous voiced audio (476 ms clip overlap).

These tests show the existing prebuffered playback scheduler can produce a controlled two-host overlap in a browser. They do not establish that Kokoro/Qwen3-TTS is currently running, that the On Air runtime has TTS, or that generated voices sound natural together. No TTS model was loaded and no audio was sent to a live project.

### Direction for On Air

- Keep one shared TTS model/engine and three distinct host voice profiles; do not load three E4B-class or three TTS models concurrently.
- Let the Director explicitly mark occasional conversational overlap (e.g. brief interjection/agreement), rather than overlap every turn. Default to one active speaker; allow a maximum of two voices at once.
- Use a shared browser audio context/mixer with per-host gain/pan, a limiter, clear captions, and a hard Stop Trio cancellation path. Use short prebuffered utterances for the first overlap-capable implementation; incremental streaming can be evaluated separately after it has an overlap-safe design.
- Track first-audio latency, total speech duration, scheduled vs measured overlap, simultaneous voiced milliseconds, clipping/limiter behavior, and Stop Trio interruption.
- Once the text conversation loop is stable, run only one or two focused listening tests with real TTS voices: (1) a short natural interjection over the tail of another host, (2) a clean non-overlap exchange plus Stop Trio during speech. Evaluate intelligibility and whether overlap feels conversational rather than chaotic.
- Keep the 32-word target optional. TTS listening and actual turn timing—not a word counter—should determine whether turns are too long.

**Scope and runtime QA:** This was a read-only reference review plus isolated test execution. The On Air `app.py`, WebUI, compose files, and containers were not modified or restarted. No unrelated containers were stopped, started, or changed. The existing current On Air runtime remains text-only with no TTS or host-generation loop.

## 8C. WebUI-authoritative inference model lifecycle and TTS shortlist (2026-12-20)

This session added the first real model lifecycle controls to the On Air WebUI. The conversation core, Director, Trio Start, persona-card activation, and TTS remain unimplemented.

### Inference model lifecycle controls

**Files changed locally:** `app.py`, `compose.yaml`, `web/index.html`; new focused tests: `tests/test_model_lifecycle.py`. These source/test changes remain local and were not committed to GitHub during this work session.

- The default configured inference model is explicitly `gemma4:e4b` via `VALKYRIE_INFERENCE_MODEL`; the only selectable models are the approved `gemma4:e4b` and `nemotron-3.5-bolt:e4b`.
- Runtime Control now has a model selector plus Load selected model and Unload inference model actions.
- `POST /api/models/load` checks the allowlist and installed model list, unloads every other resident model first, then requests the chosen model with a five-minute keep-alive and confirms it in Ollama `/api/ps`.
- `POST /api/models/unload` requests unload for every resident model and confirms that the provider is reachable and the loaded-model list is empty.
- Model Lab shares the same operation lock with load/unload. Before a Model Lab run, any manually resident inference model is explicitly unloaded; after the test, the harness checks and unloads any remaining resident model. This prevents a user-loaded Gemma model and a Model Lab Nemotron run from competing for VRAM. Keep all GPU model work serialized on the 8 GB RTX 3060.
- The UI reports actual provider state; it does not assume a request succeeded just because a button was pressed.
- These are model lifecycle controls only. They do not start or stop a conversation loop, and Trio Start remains gated with HTTP 409.

### Focused QA and observed runtime

- `python -m py_compile app.py tests\\test_model_lifecycle.py` passed.
- `python -m unittest discover -s tests -p 'test_*.py' -v` passed **14/14** (4 lifecycle tests plus 10 existing rewrite-mechanism tests). The lifecycle tests verify unload-before-switch, unloading all resident models, Model Lab pre/post unload isolation, and rejecting an unapproved model name.
- `docker compose config --quiet` passed.
- The inline WebUI JavaScript passed `node --check`.
- Rebuilt and recreated only `valkyrie-hotline-on-air-harness` using `docker compose up -d --build --no-deps personality-harness`. The Ollama container was not rebuilt or restarted.
- Live test: `GET /health` returned `{"ok":true,"service":"personality-harness"}`. `POST /api/models/load` loaded `gemma4:e4b`; the API and Ollama `/api/ps` both confirmed exactly that model was resident. `POST /api/models/unload` returned success; a fresh `/api/ps` was empty. GPU memory after unload was 1,619 MiB used / 6,418 MiB free.
- Final state: both On Air containers healthy; Gemma and Nemotron remain installed; no inference model loaded; Trio and Director stopped; Stop Trio latch active; TTS not configured. No unrelated containers were touched.

### Expressive and fast local TTS shortlist

No TTS model was downloaded, installed, loaded, or tested on this machine in this session. No TTS choice is final. Candidate descriptions below summarize upstream project/model claims; their latency numbers are not local RTX 3060 benchmarks.

1. **First benchmark candidate — [Fun-CosyVoice3-0.5B-2512](https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512), from [FunAudioLLM/CosyVoice](https://github.com/FunAudioLLM/CosyVoice).** A promising match for expressive podcast speech: instruction control includes emotion, speaking rate and volume; it supports multilingual speech and streaming. The project advertises first-audio latency as low as 150 ms. Validate Windows/container setup, VRAM use, pronunciation, expressive range, streaming behavior and real-time factor locally before choosing it.
2. **CPU fallback — [Kyutai Pocket TTS](https://github.com/kyutai-labs/pocket-tts).** A 100M-parameter streaming model intended to run on CPU, with voice cloning. Upstream reports roughly 200 ms to first audio and around 6x real time on a MacBook Air M4 using two CPU cores. Its emotional expressiveness needs listening evaluation; it may be a good way to avoid GPU contention with Gemma.
3. **Secondary comparison — [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), especially the 0.6B variants.** Offers streaming synthesis, voice design/cloning paths and natural-language style/emotion controls in supported variants; upstream advertises a very low first-packet latency. Check model/variant support for three suitable English voices, GPU memory, Windows runtime and actual voice quality before considering it.

**Initial preference:** benchmark CosyVoice3 first for expressive control, with Pocket TTS as the CPU-only fallback. Do not infer that CosyVoice3 can coexist in VRAM with Gemma from parameter count alone. The future WebUI must own one serialized GPU lifecycle across inference and any GPU TTS engine: unload Gemma before GPU TTS load/use, and verify each transition. If Pocket TTS proves expressive enough, CPU inference may be operationally simpler. Keep TTS replaceable and text-only operation available.

### TTS playback direction

Keep one shared TTS engine and three host voice profiles. Reuse the earlier Project Freya overlap work only as a reference: prebuffered short clips, a shared browser audio context/mixer, per-host gain/pan, limiter, captions and playback receipts; one active voice by default and a maximum of two simultaneous voices. The prior synthetic-PCM overlap tests did not involve model-generated voices and are not proof of On Air TTS.

After the text conversation loop is stable, compare one or two real-voice cases: a clean non-overlap exchange, and a brief natural two-host interjection followed by Stop Trio during speech. Measure time-to-first-audio, real-time factor, complete turn latency, pronunciation/intelligibility, overlap duration, pauses and cancellation. Do not optimize to a fixed 32-word cap.

## 8D. Pocket TTS CPU spoken preview and backend WebUI development adapter (2026-12-21)

This session converted the previous TTS shortlist into a local, working **single-turn spoken-preview path**. The full Trio conversation loop and Director remain unimplemented. The preview is deliberately separate from live Trio state and does not activate the unapproved persona cards.

### Existing caption behavior reviewed

Read-only inspection of the older Project Freya staging files found this caption/audio pattern:

- One reusable browser `AudioContext` at 48 kHz, a shared dynamics compressor/limiter, independent per-host gain and stereo pan.
- A full-utterance caption card appears when that audio clip starts and is removed on pause, end or error. The old renderer displayed English plus optional Japanese and Chinese lines.
- The reference does not perform word-timed subtitle alignment. Its caption is the complete utterance, synchronized to the life of the clip.
- The older prebuffered playback path can overlap up to two speakers; its incremental streaming path explicitly disallows overlap.

On Air currently reuses the **full-utterance caption principle** in a local transcript overlay. It does not yet implement phoneme/word alignment, translations or overlapping host clips.

### Pocket TTS local benchmark and choice for preview

Pocket TTS 4.0.1 was installed in a separate host-side virtual environment under `F:\Valkyrie-TTS-Lab`, outside the project source tree. A three-voice CPU benchmark used the same English sample utterance, on the Ryzen 7 5800X with two CPU threads:

| Preview role | Built-in voice | First chunk | Render time | Audio duration | Real-time factor |
|---|---|---:|---:|---:|---:|
| Freya | Anna | 198 ms | 3.020 s | 7.600 s | 2.517x |
| Silmeria | Eve | 170 ms | 2.717 s | 6.720 s | 2.474x |
| Lenneth | Marius | 130 ms | 2.178 s | 5.440 s | 2.498x |

Model cold load in that host benchmark was 6.562 s; role voice setup was about 2.1–2.3 s. The voice mapping is only an initial timbre separation for audition, not a final personality/voice approval. The sample WAVs and benchmark JSON remain on the local machine, not in GitHub.

The project now has a separate `pocket-tts` container:
- Pocket TTS 4.0.1, one shared model and three built-in role voice states.
- No GPU device assignment; the service is constrained to 2 CPUs and 2 GiB RAM.
- A persistent named cache volume, internal-only port 8001, no host port binding.
- Dockerfile pins `torch==2.14.1+cpu` from the PyTorch CPU wheel index and `tokenizers==0.23.3`. The CPU pin avoids installing CUDA libraries; tokenizer pin is necessary because Pocket TTS 4.0.1 calls an API absent in tokenizers 1.0.0.
- An import-time guard refuses a CUDA-enabled PyTorch build.
- The TTS model and voice states are currently loaded automatically when the sidecar starts. The Runtime Control page reports TTS health/device, but does **not yet** expose authoritative TTS model Load/Unload actions or backend load/unload endpoints. This is a known gap against the desired WebUI-owned lifecycle and should be addressed in a focused next change.

This was important: the first container image attempt with the current PyPI torch dependency would have pulled NVIDIA CUDA runtime libraries. That build was stopped before deployment; the final image explicitly uses the CPU wheel. The first sidecar start with tokenizers 1.0.0 hit `Tokenizer.get_vocab_size`; the image was rebuilt with 0.23.3 and then started healthy. Current container logs show model ready at 24 kHz and the three role mappings.

### Single-turn preview path

Local source files changed/added: `app.py`, `compose.yaml`, `Dockerfile`, `.dockerignore`, `web/index.html`, `tts/tts_service.py`, `tts/Dockerfile.tts`, `dev_adapter.py`, `tests/test_dev_adapter.py`, and `tests/test_preview_and_dev_adapter.py`.

- The Live conversation view now has a cue field, host selector, and **Generate spoken turn** action.
- `POST /api/preview/turn` uses the selected approved base inference model (currently Gemma 4 E4B) to generate one standalone host reply, passes exactly that text to Pocket TTS, then stores a transcript record and matching WAV.
- `GET /api/conversation` includes these preview records so the visible text and audio refer to the same turn. The WAV is served through `/api/preview/audio/<turn_id>.wav`.
- Each transcript card has a browser audio player. While it plays, the full utterance appears in the on-air caption overlay; pausing or ending playback hides the caption. The transcript card remains for replay.
- Runtime status now reports the TTS sidecar state and CPU device. The current preview route is single-turn and serializes live preview requests with inference lifecycle operations; it does not start Trio or consume Director inbox events.
- Runtime audio files and preview metadata are stored locally in `data/audio/` and `data/preview_turns.json`; they are runtime data and must not be committed.

### Development WebUI adapter

`dev_adapter.py` provides a development-only backend control adapter. The Compose environment sets `VALKYRIE_DEV_ADAPTER=true` for this local setup; the app defaults it off if the environment variable is absent. The adapter has one registered page/client, an 8-second heartbeat timeout, a bounded 32-command queue, validated turn/client IDs, and command acknowledgements.

Routes:
- `GET /api/dev/ui/state` — adapter status, playback/caption snapshot, preview transcript.
- `POST /api/dev/ui/connect` — register the current WebUI page.
- `GET /api/dev/ui/command?client_id=...` — poll for a backend-issued command.
- `POST /api/dev/ui/control` — queue `play`, `pause`, `stop`, `caption_show`, or `caption_hide`.
- `POST /api/dev/ui/heartbeat` — send playback position/duration and caption state.
- `POST /api/dev/ui/ack` — acknowledge command result.

The WebUI polls for backend commands, sends playback/caption telemetry and acknowledges completed or failed actions. The dev panel is hidden unless the adapter reports enabled. The existing `POST /api/trio/stop` safe-state route also queues a development `stop` command when a browser client is connected and returns `preview_stop_queued`; the safety latch still succeeds if no browser client is present. Audio autoplay remains subject to browser permission/user gesture; the normal embedded audio player remains available even when backend remote Play is blocked.

### Actual live turn and observed backend control

A real preview was generated from Gemma 4 E4B and Pocket TTS for Freya / Anna. The prompt asked for a welcoming first thirty seconds of a show.

Transcript:
> Something really natural is just to set the vibe immediately, maybe by saying something like, "Glad you tuned in, settle in; we've got a good few things coming up."

Observed turn metrics:
- Inference model: `gemma4:e4b`; 174 prompt tokens, 38 output tokens.
- Inference response wall time: 42.94 s; model-reported generation time: 0.58 s; 65.99 tokens/s. This was the first request after a cold model load; do not interpret the request wall time as generation speed.
- Pocket TTS voice: Anna; first chunk 418 ms; synthesis 6.733 s; output duration 9.840 s; measured real-time factor 1.461x.
- WAV: HTTP 200, `audio/wav`, valid `RIFF` header, 944,698 bytes.
- The exact reply and WAV are linked by turn ID `d039f678980548868d482201b6685708` in local preview storage.

The browser page was opened at `http://127.0.0.1:18780` and connected to the dev adapter. A backend `caption_show` command was acknowledged as `caption_shown`; a backend `play` command was acknowledged as `started`. The browser heartbeat reported playback in progress with the corresponding caption visible. After the clip's natural 9.84-second end, the browser reported `ended` and the caption was hidden. This verifies the browser audio element and caption lifecycle through the backend adapter. It does **not** constitute a subjective voice-quality review by the assistant; user audition and approval remain outstanding.

### QA and final observed runtime

- `python -m py_compile app.py dev_adapter.py tts\\tts_service.py` and compilation of every `tests/test_*.py` passed.
- `python -m unittest discover -s tests -p 'test_*.py' -v` passed **29/29**: 9 adapter unit tests, 4 model-lifecycle tests, 6 preview/adapter API tests (including the Trio safe-stop → browser Stop dispatch), and 10 rewrite-mechanism tests.
- `docker compose config --quiet` passed.
- Extracted inline WebUI JavaScript passed `node --check`.
- Live preview endpoint succeeded; transcript and WAV endpoints were fetched and verified; backend caption and Play commands were delivered and acknowledged.
- Deployed stop check after rebuilding only the harness: with the WebUI client connected, backend `POST /api/trio/stop` returned `preview_stop_queued=true`; the page acknowledged `stopped`, telemetry returned playback to `idle`, and the caption was hidden.
- TTS container reports CPU-only `torch 2.14.1+cpu`, `torch.version.cuda is None`, and `torch.cuda.is_available() is False`.
- Final observed containers: harness healthy, Pocket TTS healthy, Ollama healthy. The harness alone was rebuilt/recreated for the latest stop-route change. Ollama and Pocket TTS were not rebuilt or restarted during that final deployment; no other project containers were disturbed.
- During live preview playback, Gemma 4 E4B was the only model in Ollama `/api/ps`, with a five-minute keep-alive. At the later final status check that keep-alive had expired and `loaded_models` was empty; no alternate base model was resident. TTS remained CPU-only and did not claim or use the GPU.
- The natural-end browser snapshot retained `playback=ended`, `position_ms=duration_ms=9840`, and `caption.visible=false`. A subsequent page connection exercised the new deployed stop route; the final adapter snapshot is `playback=idle`, caption hidden, `last_ack=stopped`, and browser client connected.
- Final `/api/status`: no inference model loaded (the five-minute Gemma keep-alive had expired); TTS `ready` on `cpu`; Trio and Director stopped; `stop_latched=true`. No persona draft was activated.

### What this does and does not prove

Pocket TTS is a viable CPU speech-preview implementation on this machine and is now the first local voice engine to audition. Its built-in voices have not yet been approved for Freya/Silmeria/Lenneth character fit. The first actual Freya clip was generated and browser playback completed, but the TTS model/voices are not a final production choice.

The current implementation is **not** a full podcast runtime: one request still generates one selected host reply; the Director does not select the host, no shared conversation history is passed into successive turns, host persona cards remain unapproved/unloaded, no Trio Start exists, and overlapping host speech is not integrated. The existing full-utterance caption overlay is a useful first caption behavior only.

## 9. Implementation after model selection and personality design

1. Keep local persona drafts v1–v3 unapproved until the user reviews the three voices and preferred spoken delivery. Do not assume any draft is final.
2. The 32-word figure is a soft pacing reference only, not a strict ceiling or acceptance criterion. Prioritize short, natural conversational turns, but allow a longer reply when the thought needs it. Do not add more persona prompt prose solely to force length.
3. The conditional rewrite experiments are complete as diagnostics. v1 free paraphrase could add an unsupported detail; v2 extractive shortening could remove a distinct point. Neither should be integrated as a mandatory word-count enforcement stage. Do not continue a meaning-coverage experiment unless real text/listening tests show a concrete problem that warrants an extra pass.
4. Review the persona drafts with the user, approve concise production cards, and integrate only approved cards into the Context Builder. Preserve one active host card per generation.
5. Implement shared conversation history and transcript persistence, then validate the Context Builder: shared instructions + exactly one host personality + episode topic/research excerpt + recent group history + latest event + a short response instruction.
6. Implement the lightweight Director: use direct mention/relevance/recent speaker/basic eligibility; allow hosts to choose whether to contribute. No forced round-robin and no extra LLM call solely to choose the next host.
7. Route pending inbox events through the Director and implement clear pending → consumed/acknowledged behavior.
8. **Completed:** implement authoritative inference-model load/unload controls, serialize them with Model Lab, and verify actual Ollama loaded state. Keep the configured default Gemma 4 E4B; Nemotron remains the fallback.
9. Implement Trio Start only when conversation loop, cancellation, safe-stop handling, and truthful state reporting are real and testable.
10. The Pocket TTS CPU engine now powers a local single-turn spoken preview; this is a preview adapter only, not full live-Trio TTS. Have the user audition the three generated local voice samples and the actual Freya turn for voice character, pronunciation and pacing. If expressiveness is inadequate, benchmark Fun-CosyVoice3 0.5B separately and consider Qwen3-TTS 0.6B only as a secondary option. Keep CPU TTS and GPU inference serialized only where needed; do not co-load a GPU TTS model with Gemma on the 8 GB GPU. Later integrate the approved shared TTS engine with live turn-taking, caption alignment and Stop Trio cancellation. Keep text-only operation available.
11. After real text/TTS tests, decide whether any minimal cleanup is necessary. Start with deterministic whitespace/punctuation cleanup; avoid a second LLM pass unless a measured fluency issue justifies its latency and semantic risk.
12. Keep TTS replaceable and optional; text-only operation must continue to work.


## 10. Architecture constraints to preserve

- One shared inference model instance; never one copy per host.
- Keep conversation and Director modules in the harness initially. The one isolated CPU TTS sidecar is now justified; add no further services unless a demonstrated need justifies them.
- No Redis, broker, vector DB, elaborate agent framework, worker pool, or unnecessary infrastructure.
- Director coordinates eligibility/turn-taking; it must not dictate each sentence.
- Hosts may naturally choose not to speak.
- Keep interfaces/schema versioned and implementations replaceable.
- Personality, topic/research, group conversation, and runtime state stay separate.
- Preserve provenance for supplied research.
- TTS must remain replaceable; text-only operation must remain available as a fallback. The current Pocket TTS path is a preview adapter, not a locked production voice decision.
- Bind WebUI and Ollama to localhost; keep TTS internal-only. Do not expose to LAN/Internet without authentication and an explicit security review.

## 11. GitHub and local sync notes

Repository: `reyanntee/valkyrie-hotline-one-air`, private, default branch `main`.

This handover is the central continuation document. Keep it updated at the end of every session. Update `current.md` only as a short status/next-step summary pointing back here. Keep repository README accurate, but do not duplicate the full handoff there.

The latest local implementation and model artifacts are not automatically synchronized to GitHub. The local seven-case fixture, PowerShell runner, persona-aware five-turn runner, persona drafts v1–v3, v2/v3/v4/v5/v6 fixtures, and persona scorecards are local project files; raw run JSON/CSV and Model Lab runtime data remain local and are not committed. If syncing source is requested, inspect repository state first and commit source/config/docs deliberately. Never commit model weights, runtime data, secrets, or temporary test output.

## 12. Minimal prompt for the next chat

> Continue Valkyrie Hotline — On Air. Read the repository's latest `handover.md` first; it is the single source of truth. `gemma4:e4b` is the selected base model; Nemotron 3.5 Bolt E4B remains the fallback. WebUI-authoritative inference load/unload controls are implemented. A local Pocket TTS 4.0.1 CPU sidecar and a one-turn Gemma + audio preview have now been implemented and live-tested. The backend development adapter can control the local WebUI audio and captions; the latest test reached playback-ended and caption-hidden state. Three built-in voice samples and the actual Freya turn still need user audition/voice approval. Persona drafts v1–v3 remain unapproved. Treat 32 words as an optional pacing reference, not a hard limit. The preview is not the live Trio: implement the shared conversation history, lightweight Director consume/route/selection and safe cancellation next. Do not activate persona drafts without approval, do not add another GPU-resident model, and do not disturb unrelated containers. Follow STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT.
