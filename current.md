# Current project status

**Project:** Valkyrie Hotline — On Air  
**Status:** Local two-container foundation running; conversational base-model evaluation in progress.  
**Last updated:** 2026-12-20

## Current state

- Local WebUI: http://127.0.0.1:18780
- Project-specific Ollama API: http://127.0.0.1:11435
- Containers: `valkyrie-hotline-on-air-harness` and `valkyrie-hotline-on-air-ollama`, both healthy at last verification.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Installed models: `nemotron-3.5-bolt:e4b` and `gemma4:e4b`.
- Qwen 3.5 is explicitly excluded from this comparison.
- Model Lab is operational; three results are saved locally.
- Initial matched research-context tests measured 45.76 tokens/s for Nemotron and 65.54 tokens/s for Gemma. More grammar/continuity tests are required before selection.
- Recommended context: 4K; batch size 64; only one model loaded/tested at a time.
- WebUI has Overview, Live conversation, Model Lab, Episode topic, and Runtime control.
- Topic persistence, Director inbox input, and Stop Trio safe-state latch are implemented.
- Conversation core, Director consumption/routing, Trio Start, personality cards, authoritative model controls, and TTS are not implemented yet.

## Next action

Expand the matched conversational test suite for the two installed models: casual banter, follow-up continuity, playful disagreement, topic transitions, use of researched excerpts, uncertainty, brevity, and a short multi-turn exchange.

After evaluating the base model, define host personalities with the user and implement the shared conversation core and lightweight Director.

## Single source of truth for continuation

Read **[handover.md](./handover.md)** before doing implementation work. It contains the full verified machine state, exact model settings/results, known limitations, SOP, architecture constraints, and minimal next-chat prompt.

All changes must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**
