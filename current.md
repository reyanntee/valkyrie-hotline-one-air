# Current project status

**Project:** Valkyrie Hotline — On Air  
**Status:** Local two-container foundation running; seven-case suite and two true five-turn shared-history comparisons completed. Initial base model selected: `gemma4:e4b`.  
**Last updated:** 2026-12-20

## Current state

- Local WebUI: http://127.0.0.1:18780
- Project-specific Ollama API: http://127.0.0.1:11435
- Containers: `valkyrie-hotline-on-air-harness` and `valkyrie-hotline-on-air-ollama`; both healthy at final verification.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Only comparison candidates: `nemotron-3.5-bolt:e4b` and `gemma4:e4b`. Qwen 3.5 is excluded.
- Fixed seven-case evaluation: 14 successful generations, seven per model.
- Two five-turn shared-history scenarios completed: 10 generations per candidate across two different fictional topics, with matched settings and the same manual rubric.
- Two-scenario mean manual quality score: Gemma 4 E4B 84.25/100; Nemotron 3.5 Bolt E4B 82.50/100. Gemma's 1.75-point lead is modest, not statistically conclusive, but it showed stronger conversational linkage and social warmth.
- Pooled generation rates are effectively tied: Gemma 66.39 tokens/s; Nemotron 65.66 tokens/s. Mean cold load across the two scenarios: Gemma 43.18 s; Nemotron 54.51 s.
- First-turn GPU snapshots showed approximately 0.7–0.8 GiB more headroom with Gemma; these are not controlled peak-memory measurements.
- **Initial base model selected: `gemma4:e4b`.** Keep Nemotron installed as a fallback.
- Both models were resident only during their own turns 1–4 and verified unloaded after turn 5 in each scenario.
- The comparisons used 4K context, batch 64, a 96-token output cap, and native model acceleration. No TTS was started.
- WebUI has Overview, Live conversation, Model Lab, Episode topic, and Runtime control.
- Topic persistence, Director inbox input, and Stop Trio safe-state latch are implemented.
- Conversation core, Director consumption/routing, Trio Start, host personality cards, authoritative model controls, TTS, and text-polishing stage are not implemented.

## Next action

Work with the user to define Freya, Silmeria, and Lenneth's distinct personalities. Then implement the shared conversation core and lightweight Director with `gemma4:e4b` as the initial base model. Plan a small end-of-turn grammar/fluency polish stage that preserves meaning and facts, stores raw and polished text separately, and fails open; start with deterministic cleanup before considering a same-model proofread pass.

## Single source of truth for continuation

Read **[handover.md](./handover.md)** before doing implementation work. It contains the complete verified state, test settings/results, limitations, SOP, architecture constraints, model choice, and next tasks.

All changes must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**
