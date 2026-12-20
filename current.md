# Current project status

**Project:** Valkyrie Hotline — On Air  
**Status:** Local two-container foundation running; Gemma 4 E4B selected. WebUI-authoritative inference model load/unload controls implemented and live-tested; model operations serialized with Model Lab. TTS shortlist identified (CosyVoice3 0.5B first benchmark, Pocket TTS CPU fallback, Qwen3-TTS 0.6B secondary); no TTS is installed yet. Shared conversation core and Director remain unimplemented.  
**Last updated:** 2026-12-20

## Current state

- Local WebUI: http://127.0.0.1:18780
- Project-specific Ollama API: http://127.0.0.1:11435
- Project containers: valkyrie-hotline-on-air-harness and valkyrie-hotline-on-air-ollama; both healthy at final verification.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Only base-model candidates evaluated: nemotron-3.5-bolt:e4b and gemma4:e4b. Qwen 3.5 is excluded.
- The two neutral five-turn comparisons selected Gemma 4 E4B (84.25/100 vs Nemotron 82.50/100 average); Nemotron remains a fallback.
- Three Gemma persona-guided tests completed using local draft card sets v1–v3. The cards remain unapproved and are not loaded by the live application.
- Keep spoken replies quick and natural, usually one or two sentences. 32 words is an optional pacing reference, not a hard ceiling or acceptance criterion.
- Rewrite v1 (free paraphrase) could add an unsupported detail; rewrite v2 (extractive-only) could still remove a distinct point. Both are diagnostic experiments only; do not add a mandatory rewrite just to meet a word count.
- Detailed experiment review: tests/rewrite_mechanism_scorecard_v1_v2.md. Local runner/tests and raw JSON/CSV remain on the Windows machine and are not committed.
- Topic persistence, Director inbox input, and Stop Trio safe-state latch are implemented.
- **Implemented:** authoritative inference load/unload controls, one-model switching, Model Lab/lifecycle serialization, pre/post unload isolation for Model Lab, and verified actual Ollama state.
- **Still not implemented:** shared conversation core, Director consumption/routing, Trio Start, live persona-card loading, and TTS.

## TTS overlap reference test result

The read-only Project Freya reference uses one shared TTS engine with per-host profiles and a prebuffered browser mixer that permits up to two simultaneous voices. Two isolated synthetic-PCM tests passed: scheduler unit test (520 ms estimated voiced overlap; third speaker rejected) and headless-browser playback (both clips completed; 480 ms estimated voiced overlap). The incremental streaming path explicitly disallows overlap. These tests validate playback scheduling only—not actual TTS voice quality or the On Air runtime. No external container was started or changed. See `handover.md` Section 8B.

## Next action

Review persona drafts v1–v3 with the user, then implement the shared conversation core and lightweight Director. Once text generation and turn-taking are stable, benchmark Fun-CosyVoice3 0.5B, with Pocket TTS as the CPU fallback and Qwen3-TTS 0.6B as a secondary candidate; then integrate one shared TTS engine with distinct host profiles and a two-speaker overlap-capable mixer. Validate with one or two real-voice listening tests and Stop Trio interruption. Judge pacing by intelligibility and listening quality, not a fixed word count.

## Single source of truth for continuation

Read **[handover.md](./handover.md)** before doing implementation work. It contains the complete verified state, test settings/results, limitations, SOP, architecture constraints, model choice, persona tests, rewrite experiments and next tasks.

All changes must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

README.md is the project overview; handover.md is the single source of truth for session continuation. Update handover.md at the end of each work session.
