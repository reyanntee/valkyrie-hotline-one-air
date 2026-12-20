# Valkyrie Hotline — On Air: Current Handover

**Last updated:** 2026-12-20  
**Project:** Valkyrie Hotline — On Air  
**Repository:** https://github.com/reyanntee/valkyrie-hotline-one-air  
**Current phase:** Foundation complete; seven-case suite and first true five-turn shared-history comparison completed  
**Next task:** Run a second, different five-turn scenario with the same variables before selecting the base model. Then define the hosts’ distinct personalities with the user before implementing the shared conversation core and lightweight Director.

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

Two project containers are running:

| Service | Container | Image | Host binding |
|---|---|---|---|
| Personality harness / WebUI | `valkyrie-hotline-on-air-harness` | `valkyrie-hotline-harness:bootstrap` | `127.0.0.1:18780 → 8000` |
| Inference | `valkyrie-hotline-on-air-ollama` | `ollama/ollama:0.40.24` | `127.0.0.1:11435 → 11434` |

- Harness → Ollama internal URL: `http://ollama:11434`.
- Host Ollama API: `http://127.0.0.1:11435`.
- WebUI: `http://127.0.0.1:18780`.
- Ollama image pinned to `0.40.24`; cloud features disabled with `OLLAMA_NO_CLOUD=true`.
- Model storage: `models/ollama`.
- Harness uses Python standard library only. No pip dependencies are needed for current text-only tests.
- Last observed QA: both containers healthy; harness health endpoint OK; Ollama API responsive.

### Important local files

- `compose.yaml`, `Dockerfile`
- `app.py` — stdlib HTTP harness, topic/runtime APIs, Director inbox, Model Lab
- `web/index.html` — vertical navigation UI and Model Lab
- `README.md` — local deployment and test notes
- `SOP.md` — mandatory implementation SOP
- `HANDOFF.md` — local case-insensitive equivalent of this handover document
- `data/topic.json`, `data/runtime.json`, `data/incoming_events.json`, `data/model_lab.json`
- `tests/conversation_suite_v1.json` — fixed seven-case matched prompt fixture
- `tests/run_conversation_suite.ps1` — sequential Model Lab runner with unload checks and named-case continuation
- `tests/scorecard_v1.md` — qualitative first-pass evaluation
- `tests/multiturn_exchange_v1.json` — first diagnostic five-turn fixture (speaker-prefix/truncation issue; not used for final scoring)
- `tests/multiturn_exchange_v2.json` — corrected five-turn shared-history fixture
- `tests/run_multiturn_comparison.py` — standard-library sequential runner with per-turn metrics and unload verification
- `tests/multiturn_scorecard_template.md` and `tests/multiturn_scorecard_v2.md` — scoring rubric and completed comparison
- `data/conversation_suite_v1_results_complete_20261220.json` — local machine-readable seven-case results
- `data/multiturn_v2_results_20261220.json` and `.csv` — local five-turn results and per-turn variables; runtime test output is not committed
- `models/ollama` — persistent model store; do not delete

Local source files and model weights are on the Windows machine. Do not commit model weights, runtime data, or secrets to GitHub. The GitHub repository is documentation-focused at present; do not assume the local source implementation is already synchronized there.

## 4. WebUI status

Open **http://127.0.0.1:18780**. Vertical menu:

1. **Overview** — harness, inference, TTS, trio, and Director status.
2. **Live conversation** — shared transcript surface and user input composer (“Send to Director”).
3. **Model Lab** — test the two candidates with matching prompts and optional research excerpts; run sequentially; view saved output and timings.
4. **Episode topic** — title and background editor with local persistence.
5. **Runtime control** — Stop Trio safe-state control.

### Implemented

- Topic save/read persists across harness restarts.
- Stop Trio sets `trio_running=false`, `director_running=false`, `stop_latched=true`.
- Director inbox accepts and persists user-input events at `POST /api/director/input`. Pending items appear in the Live conversation view.
- Model Lab APIs and UI work. Results persist to `data/model_lab.json`.
- Model Lab allows only the two chosen model tags and serializes tests.
- Model Lab sets `keep_alive: 0`, so the test model unloads after a request.

### Not implemented yet — do not claim otherwise

- Conversation core and host generation loop. Transcript API currently returns no host messages.
- Director consumption, acknowledgement, routing, turn eligibility, and host selection. Inbox events remain pending.
- Trio Start; currently HTTP 409 because the runtime is not implemented.
- Authoritative operator UI controls for loading/unloading the configured base model (outside Model Lab).
- Host personality cards. Names are assigned, but detailed traits/voices/behaviors still need user design.
- TTS.
- Stop Trio cancellation of an active generation has not yet been exercised because no conversation-generation loop exists.

The transcript UI and Director input handoff are real surfaces/contracts, but they are not a functioning live trio yet.

## 5. Model selection: only two candidates

The user explicitly chose to compare **only** these two candidates. **Do not include Qwen 3.5 in this evaluation**; it was used in the other project.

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
- Single active test lock prevents simultaneous model runs.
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

## 8. Matched evaluation status and next step

### Fixed seven-case suite v1

The first fixed conversational grammar suite is complete. It produced **14 successful generations: seven per candidate**, covering casual banter, four prior turns of continuity context, playful disagreement, topic transition, supplied research, uncertainty, and natural brevity.

| Model | Average cold load | Mean per-run generation rate |
|---|---:|---:|
| Nemotron 3.5 Bolt E4B | 58.74 s | 48.28 tokens/s |
| Gemma 4 E4B | 52.06 s | 60.54 tokens/s |

One initial Nemotron load attempt failed during case 04 when Ollama's llama-server exited while loading a tensor. One isolated retry succeeded with unchanged settings; the failure and recovery remain recorded locally. The seven-case scorecard is `tests/scorecard_v1.md`.

### True sequential five-turn exchange v2 (2026-12-20)

A five-generated-turn exchange was completed for each candidate using the same fictional episode notes, same system prompt, same five speaker cues, and same sampling settings. Each generated response was appended as an assistant message; the next API call included the full conversation history plus the next speaker cue. Speaker labels are stored separately rather than injected into the generated text. Host names are neutral labels only; no personality cards were used.

**Test settings:** 4,096 context; batch 64; output cap 96 tokens (raised from 64 because a diagnostic v1 turn reached the old cap mid-sentence); temperature 0.8; top_p 0.9; repeat_penalty 1.05; thinking disabled. Each model stayed resident for its own five turns and was unloaded after turn 5. Only one candidate was loaded at a time. The existing Model Lab endpoint, app.py, Compose files, and live runtime were not changed.

| Variable | Nemotron 3.5 Bolt E4B | Gemma 4 E4B |
|---|---:|---:|
| Manual weighted quality score | 82.0 / 100 | 85.5 / 100 |
| Cold load | 50.78 s | 46.90 s |
| Aggregate generation rate | 64.25 tokens/s | 65.14 tokens/s |
| Mean per-turn generation rate | 64.93 tokens/s | 65.88 tokens/s |
| Total generation time | 2.335 s | 3.117 s |
| Prompt tokens, first → final turn | 372 → 709 | 372 → 764 |
| Total prompt tokens processed over five requests | 2,707 | 2,819 |
| Total output tokens | 150 | 203 |
| Resident turns 1–4 / unloaded after turn 5 | Yes / Yes | Yes / Yes |

**Qualitative interpretation:** Gemma was slightly smoother at callbacks and turn-to-turn linkage, especially when using the eight-of-twelve repaired-items fact and carrying it into the neighbourhood-value turn. Nemotron was more concise and preserved the monthly-versus-undecided-weekly-expansion distinction well. Both stayed grammatical, kept speculative ideas hedged, had no factual contradictions, and avoided unsupported confident claims in this exchange. Both ended with useful follow-up questions.

**GPU observation:** first-turn snapshots showed about 6,760 MiB total GPU memory used with Nemotron resident and 5,969 MiB with Gemma resident; idle use immediately before the test was about 1,479 MiB. This suggests Gemma left roughly 0.8 GiB more headroom in this run, but these are single snapshots, not controlled peak-memory measurements.

The weighted quality gap is only **3.5 points** (Gemma ahead), below the five-point threshold for selecting a permanent winner from one exchange. Aggregate generation rates are effectively tied (difference 0.89 tokens/s); Gemma cold-loaded about 3.9 seconds faster. The completed manual scorecard is `tests/multiturn_scorecard_v2.md`; the reusable variables/rubric are in `tests/multiturn_scorecard_template.md`.

### Diagnostic v1 note

The first five-turn diagnostic run used speaker-prefixed assistant history, which induced repeated speaker labels in generated dialogue, and one Gemma response reached the 64-token cap mid-thought. Its raw JSON/CSV are retained locally for transparency, but it is **not used for the v2 quality score**. V2 removed labels from message content, instructed the model to output spoken words only, and increased the test-only output cap to 96.

### Next action

1. Run one more different five-turn shared-history scenario (for example, a gentle disagreement and a transition driven by an uncertain research fact) with the same v2 method, settings, and scored variables.
2. Combine the two five-turn quality scores and factual-integrity observations. Gemma is the current provisional leader, not a final winner.
3. After the second scenario, decide the base model with the user. Do not score host differentiation until personality cards have been designed.
4. Then work with the user to define Freya, Silmeria, and Lenneth's distinct personalities before implementing the shared conversation core and lightweight Director.

**Boundaries:** The largest prompt in this five-turn scenario was 764 tokens; 4K context was ample for this short test but this does not prove capacity for a long live transcript plus personality cards. This was a controlled evaluation using sequential Ollama API calls, not the functioning live trio or Director runtime. The raw JSON/CSV and all local model outputs remain in `data/` and must not be committed.
## 9. Implementation after model selection and personality design

1. Work with the user to define the distinct personalities of Freya, Silmeria, and Lenneth. Do not invent their traits.
2. Create concise, versioned personality cards.
3. Implement shared conversation history and transcript persistence.
4. Build a Context Builder: shared instructions + exactly one host personality + episode topic/research excerpt + recent group history + latest event + concise response target.
5. Implement the lightweight Director: use direct mention/relevance/recent speaker/basic eligibility; allow hosts to choose whether to contribute. No forced round-robin and no extra LLM call solely to choose the next host.
6. Route pending inbox events through the Director and implement clear pending → consumed/acknowledged behavior.
7. Implement authoritative load/unload controls for the configured inference model and observe actual Ollama loaded state.
8. Implement Trio Start only when conversation loop, cancellation, safe-stop handling, and truthful state reporting are real and testable.
9. Add replaceable TTS only after text conversation is stable.

## 10. Architecture constraints to preserve

- One shared inference model instance; never one copy per host.
- Keep logical modules in the harness initially; two containers only unless a demonstrated need justifies more.
- No Redis, broker, vector DB, elaborate agent framework, worker pool, or unnecessary infrastructure.
- Director coordinates eligibility/turn-taking; it must not dictate each sentence.
- Hosts may naturally choose not to speak.
- Keep interfaces/schema versioned and implementations replaceable.
- Personality, topic/research, group conversation, and runtime state stay separate.
- Preserve provenance for supplied research.
- TTS remains optional; text-only operation must work without it.
- Bind WebUI and Ollama to localhost. Do not expose to LAN/Internet without authentication and an explicit security review.

## 11. GitHub and local sync notes

Repository: `reyanntee/valkyrie-hotline-one-air`, private, default branch `main`.

This handover is the central continuation document. Keep it updated at the end of every session. Update `current.md` only as a short status/next-step summary pointing back here. Keep repository README accurate, but do not duplicate the full handoff there.

The latest local implementation and model artifacts are not automatically synchronized to GitHub. The local seven-case fixture, PowerShell runner, and qualitative scorecard are local project files; the raw consolidated run output and Model Lab runtime data remain local and are not committed. If syncing source is requested, inspect repository state first and commit source/config/docs deliberately. Never commit model weights, runtime data, secrets, or temporary test output.

## 12. Minimal prompt for the next chat

> Continue Valkyrie Hotline — On Air. Read the repository's latest `handover.md` first; it is the single source of truth. Inspect the local project and follow STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT. Run a second five-turn shared-history scenario comparing only Nemotron 3.5 Bolt E4B and Gemma 4 E4B with the existing v2 variables, then combine scores before choosing the base model. After that, define the three hosts' personalities with the user and proceed to the shared conversation core and lightweight Director. Do not disturb unrelated containers or claim Trio/Director runtime or TTS is implemented.
