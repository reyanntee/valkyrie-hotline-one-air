# Current project status

**Project:** Valkyrie Hotline — On Air  
**Status:** Local two-container foundation running; initial base model selected (`gemma4:e4b`). Two neutral five-turn comparisons and one persona-guided five-turn test completed.  
**Last updated:** 2026-12-20

## Current state

- Local WebUI: http://127.0.0.1:18780
- Project-specific Ollama API: http://127.0.0.1:11435
- Containers: `valkyrie-hotline-on-air-harness` and `valkyrie-hotline-on-air-ollama`; both healthy at final verification.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Only base-model candidates evaluated: `nemotron-3.5-bolt:e4b` and `gemma4:e4b`. Qwen 3.5 is excluded.
- Fixed seven-case evaluation: 14 successful generations, seven per candidate.
- Two neutral five-turn shared-history scenarios completed: Gemma 84.25/100 and Nemotron 82.50/100 average manual quality score. Gemma remains the selected initial base model; Nemotron is retained as fallback.
- Separate persona-guided Gemma five-turn test completed using local draft `personas/host_personas_v1.json`: conversation score 78.0/100; overall host differentiation 4.3/5.
- Persona test result: Freya showed a strategic/cultural lens, Silmeria practical design analysis, Lenneth heritage/community concern. The perspectives are promising, but all responses were 38–51 words and somewhat formal/abstract; two interpretations exceeded the evidence in the test notes.
- Persona source: explicit original Valkyrie Hotline `team_personas.py` and the public Silmeria/Lenneth profile speech-style fields. Private memory stores were not used.
- The new persona cards are a draft for review, not final user-approved identities and not yet integrated into the live On Air app. The runner applies exactly one active speaker card per turn while retaining shared history.
- Persona-test settings: 4K context, batch 64, output cap 96, temperature 0.8, top_p 0.9, repeat penalty 1.05, thinking off. Model unloaded after turn 5.
- WebUI has Overview, Live conversation, Model Lab, Episode topic, and Runtime control.
- Topic persistence, Director inbox input, and Stop Trio safe-state latch are implemented.
- Conversation core, Director consumption/routing, Trio Start, live persona-card loading, authoritative model controls, TTS, and text-polishing stage are not implemented.

## Next action

Review and refine the local draft cards at `personas/host_personas_v1.json` with the user. Preserve the distinct perspectives, but tighten ordinary turns to roughly 15–35 spoken words and require unsupported cultural or emotional interpretations to be framed as possibilities rather than facts. Approve and version the cards before integrating them into the live Context Builder and conversation core. Then implement the lightweight Director using `gemma4:e4b`. Keep the meaning-preserving text-polish stage as a later implementation step.

## Single source of truth for continuation

Read **[handover.md](./handover.md)** before doing implementation work. It contains the complete verified state, test settings/results, limitations, SOP, architecture constraints, model choice, persona-test outcome, and next tasks.

All changes must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**
