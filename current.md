# Current project status

**Project:** Valkyrie Hotline — On Air  
**Status:** Local two-container foundation running; first fixed suite and first true five-turn shared-history comparison completed.  
**Last updated:** 2026-12-20

## Current state

- Local WebUI: http://127.0.0.1:18780
- Project-specific Ollama API: http://127.0.0.1:11435
- Containers: `valkyrie-hotline-on-air-harness` and `valkyrie-hotline-on-air-ollama`; both healthy at final verification.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Only comparison candidates: `nemotron-3.5-bolt:e4b` and `gemma4:e4b`. Qwen remains excluded.
- Fixed seven-case evaluation: 14 successful generations, seven per model. Average generation speed: Nemotron 48.28 tokens/s; Gemma 60.54 tokens/s.
- Sequential five-turn comparison: five generated turns per model, with each reply included in the next request's shared history. No live trio runtime was implemented.
- Manual weighted five-turn quality score: Gemma 85.5/100; Nemotron 82.0/100. The 3.5-point gap is below the selection threshold; Gemma is provisionally ahead, not the final winner.
- Five-turn aggregate generation speed: Gemma 65.14 tokens/s; Nemotron 64.25 tokens/s. Cold load: 46.90 s and 50.78 s respectively.
- Both models were resident only during their own five turns and verified unloaded after turn five. Final Ollama loaded-model list is empty.
- The corrected v2 test used 4K context, batch 64 and a 96-token output cap. The earlier diagnostic v1's 64-token cap truncated one turn; v1 is not used for scoring.
- WebUI has Overview, Live conversation, Model Lab, Episode topic, and Runtime control.
- Topic persistence, Director inbox input, and Stop Trio safe-state latch are implemented.
- Conversation core, Director consumption/routing, Trio Start, host personality cards, authoritative model controls, and TTS are not implemented.

## Next action

Run a second, different five-turn shared-history scenario with the same v2 methodology and comparison variables. Combine both quality/factual-integrity results before selecting the base model. Then define Freya, Silmeria, and Lenneth's personalities with the user before implementing the shared conversation core and lightweight Director.

## Single source of truth for continuation

Read **[handover.md](./handover.md)** before doing implementation work. It contains the complete verified state, test settings/results, limitations, SOP, architecture constraints, and next tasks.

All changes must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**