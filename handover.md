# Valkyrie Hotline — On Air: Current Handover

**Last updated:** 2026-12-20  
**Project:** Valkyrie Hotline — On Air  
**Repository:** https://github.com/reyanntee/valkyrie-hotline-one-air  
**Current phase:** Foundation and conversational-model evaluation  
**Next task:** Expand the matched grammar/conversation test suite for Nemotron 3.5 Bolt E4B and Gemma 4 E4B. Then implement the shared conversation core and lightweight Director.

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

**Current interpretation:** Gemma has shown higher measured throughput in the matched Model Lab tests. Both have returned concise, grammatical, conversational dialogue and used supplied facts naturally. The sample is still too small to choose a winner. Expand the controlled test suite before locking a model.

There are **three saved test records** in local `data/model_lab.json`: one Nemotron and two Gemma.

## 6. Model Lab API and behavior

- `POST /api/lab/test` — run one test against the two allow-listed tags.
- `GET /api/lab/results` — retrieve saved results.
- Saved results: `data/model_lab.json`, `schema_version: 1`.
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

## 8. Immediate next work: expand conversational evaluation

Continue using Model Lab and compare only Nemotron and Gemma with identical inputs/settings. Do not add TTS yet.

Create a small fixed prompt suite:

1. **Casual banter:** quick spontaneous reaction and humor.
2. **Follow-up continuity:** refer to a specific earlier conversational detail without restating the setup.
3. **Playful disagreement:** disagree lightly without turning into a debate essay.
4. **Topic transition:** move naturally to a related point.
5. **Research excerpt:** incorporate one supplied fact naturally, not as a report.
6. **Uncertainty:** avoid inventing details not present in the excerpt.
7. **Brevity:** answer in one or two fluent sentences without awkwardly forcing an exact word count.

Then test a short shared multi-turn exchange (3–5 turns) for continuity. Score outputs manually on grammar, naturalness, warmth/humor, non-assistant-like phrasing, context retention, use of supplied facts, brevity, repetition, and host differentiation. Measure speed separately. Use more than one prompt before selecting a winner.

Do not increase context preemptively. Confirm whether 4K is enough for the actual prompt composition.

## 9. After base-model evaluation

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

The latest local implementation and model artifacts are not automatically synchronized to GitHub. If syncing source is requested, inspect repository state first and commit source/config/docs deliberately. Never commit model weights, runtime data, secrets, or temporary test output.

## 12. Minimal prompt for the next chat

> Continue Valkyrie Hotline — On Air. Read the repository's latest `handover.md` first; it is the single source of truth. Inspect the current local project before editing, follow STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT, and continue with the next task listed in the handover. Do not disturb other projects or containers. Only compare Nemotron 3.5 Bolt E4B and Gemma 4 E4B; Qwen is excluded. Do not claim the trio/Director runtime or TTS is implemented.
