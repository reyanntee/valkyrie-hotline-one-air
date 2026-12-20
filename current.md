# Current project status

**Project:** Valkyrie Hotline — On Air  
**Status:** Local two-container foundation running; first matched conversational evaluation suite completed.  
**Last updated:** 2026-12-20

## Current state

- Local WebUI: http://127.0.0.1:18780
- Project-specific Ollama API: http://127.0.0.1:11435
- Containers: `valkyrie-hotline-on-air-harness` and `valkyrie-hotline-on-air-ollama`; both healthy at final verification.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Installed comparison models: `nemotron-3.5-bolt:e4b` and `gemma4:e4b`. Qwen remains excluded.
- Seven matched conversational cases completed: 14 successful generations, seven per model. One initial Nemotron model-load failure was recovered by one isolated retry; the attempt is retained in the local result record.
- Average throughput: Nemotron 48.28 tokens/s; Gemma 60.54 tokens/s. Average cold load: 58.74 s and 52.06 s respectively.
- First-pass quality impression: Gemma showed smoother continuity/playful flow; Nemotron integrated the supplied seven-day research fact more accurately and was generally more concise. No final model winner selected.
- All successful suite requests verified model unload; final Ollama loaded-model list was empty.
- Recommended context remains 4K, batch 64, one test at a time.
- WebUI has Overview, Live conversation, Model Lab, Episode topic, and Runtime control.
- Topic persistence, Director inbox input, and Stop Trio safe-state latch are implemented.
- Conversation core, Director consumption/routing, Trio Start, host personality cards, authoritative model controls, and TTS are not implemented.

## Next action

Extend the evaluation with several prompt variants and a true sequential 3–5-turn exchange (carry generated turns into the next request). Keep the two models isolated and sequential. Then work with the user to define Freya, Silmeria, and Lenneth's distinct personalities before implementing the shared conversation core and lightweight Director.

## Single source of truth for continuation

Read **[handover.md](./handover.md)** before doing implementation work. It contains the complete verified state, test settings/results, limitations, SOP, architecture constraints, and next tasks.

All changes must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**