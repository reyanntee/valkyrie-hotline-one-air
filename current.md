# Current project status

**Project:** Valkyrie Hotline — On Air  
**Last updated:** 2026-12-21  
**Status:** Gemma 4 E4B selected; authoritative inference controls verified; local Pocket TTS CPU sidecar and single-turn spoken preview working; backend development adapter confirmed controlling WebUI playback and captions. Full shared conversation core, Director loop and Trio Start are still not implemented.

## Runtime

- WebUI: http://127.0.0.1:18780
- Ollama API: http://127.0.0.1:11435
- Containers: `valkyrie-hotline-on-air-harness`, `valkyrie-hotline-on-air-ollama`, `valkyrie-hotline-on-air-tts` — all healthy at final observation.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- `gemma4:e4b` is the only approved inference default; `nemotron-3.5-bolt:e4b` remains fallback. One E4B model at a time.
- Pocket TTS 4.0.1 runs CPU-only (PyTorch 2.14.1+cpu), two CPU threads, isolated sidecar; no GPU assignment. It auto-loads at sidecar start; Runtime Control TTS Load/Unload buttons and backend lifecycle endpoints are not yet implemented.

## New spoken-preview path (2026-12-21)

- Live conversation creates one selected-host reply using Gemma, synthesizes the same text with Pocket TTS, persists the transcript and WAV, and offers an audio player.
- Built-in preview voices: Freya/Anna, Silmeria/Eve, Lenneth/Marius. These are audition candidates, not approved production voices.
- Full utterance caption appears during playback and clears on pause/end. No word timing/phoneme alignment yet.
- Development-only backend adapter can issue Play/Pause/Stop/Caption Show/Hide commands and observe playback/caption telemetry. Local Compose enables it with `VALKYRIE_DEV_ADAPTER=true`; the app default is disabled.
- Actual Freya preview turn `d039f678980548868d482201b6685708` was generated and verified: 9.84s WAV, HTTP 200, RIFF header. Backend-issued caption and Play commands were acknowledged; browser telemetry reached `ended` and `caption.visible=false`.
- The preview is one standalone turn only. It does not use the unapproved persona cards, shared group history, or Director-selected host turns.

## QA and constraints

- `python -m unittest discover -s tests -p 'test_*.py' -v`: **29/29 passed**.
- `py_compile`, `docker compose config --quiet`, and inline WebUI JS `node --check`: passed.
- All three project containers healthy; Ollama was not rebuilt or restarted. No unrelated containers touched.
- Local preview WAV and metadata live in `data/audio/` and `data/preview_turns.json`; do not commit. Model weights/runtime outputs/secrets also stay local.
- Persona drafts v1–v3 remain unapproved. 32 words remains a soft pacing reference, not a hard cap.

## Next

First add authoritative TTS model Load/Unload APIs and Runtime Control buttons; Pocket TTS currently auto-loads with its sidecar. Then ask the user to audition the samples/Freya turn and review persona cards, followed by persistent shared conversation history and lightweight Director consume/route/selection. Keep Trio Start disabled until cancellation and safe-stop behavior are real.

Read **[handover.md](./handover.md)** for the full verified state, benchmark metrics, architecture, routes and session notes. It remains the single source of truth.

**SOP:** STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT.
