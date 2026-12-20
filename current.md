# Current project status

**Project:** Valkyrie Hotline — On Air  
**Last updated:** 2026-12-21  
**Status:** The three-host continuous conversation and one-turn-ahead Gemma/Pocket TTS pipeline remain deployed. A crisp spoken-delivery prompt pass and explicit English TTS loading are now live. The audition map is Freya/Jane, Silmeria/Eve and Lenneth/Mary. A fresh three-host exchange completed with valid WAVs for all three voices. User listening, accent acceptance and browser-level gapless playback remain outstanding.

## Runtime

- WebUI: http://127.0.0.1:18780
- Ollama API: http://127.0.0.1:11435
- Containers: On Air harness, Ollama 0.40.24 and Pocket TTS 4.0.1; all healthy at final observation.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Inference: Gemma 4 E4B selected; Nemotron 3.5 Bolt E4B fallback. Gemma explicitly unloaded after the latest audition; no inference model is resident.
- TTS: Pocket TTS 4.0.1, CPU-only PyTorch, 2 CPU threads, 24 kHz mono output, speech-clarity-v1. The model now explicitly loads with `language="english"`; it still auto-loads on sidecar startup. Authoritative TTS Load/Unload controls remain outstanding.
- Voice map: **Freya → Jane, Silmeria → Eve, Lenneth → Mary**. All are English audition presets provisionally chosen for a consistent General American accent direction. This is not final voice approval.
- Runtime state: Trio stopped, Director stopped, `stop_latched=true`; TTS ready on CPU.

## Spoken delivery refinement

The live prompt now leads with the point, prefers short clauses and everyday English, asks for one fresh contribution and a specific callback, and discourages repeated openings, paraphrase, jargon, abstract/consultant wording and automatic questions. Host lenses are more distinct:
- Freya: quick, poised, creatively observant, lightly witty.
- Silmeria: crisp, practical, precise and quietly wry.
- Lenneth: warm, measured and human-centred.

The 25–40-word range remains soft pacing guidance, not a hard cap. The official persona drafts v1–v3 remain unapproved and are not loaded; temporary audition lenses are still in use.

## Latest controlled live audition (2026-12-21)

A fresh live three-turn exchange completed in order Freya → Silmeria → Lenneth using Jane → Eve → Mary.

| Host | Words | Inference wall time | TTS synthesis | Speech duration | First audio |
|---|---:|---:|---:|---:|---:|
| Freya / Jane | 28 | 46.33 s* | 8.685 s | 9.36 s | 819 ms |
| Silmeria / Eve | 34 | 1.47 s | 8.205 s | 11.04 s | 178 ms |
| Lenneth / Mary | 30 | 1.71 s | 8.324 s | 10.64 s | 121 ms |

*Freya's wall time includes Gemma cold loading. The later two requests took 1.47 s and 1.71 s. This is one controlled sample, not evidence of a new inference-speed improvement.

All three WAV files returned HTTP 200 and passed RIFF/WAVE validation. TTS synthesis stayed single-flight. The next host's text was generated while the current TTS job ran; the measured TTS generation times support the existing look-ahead approach but do not prove gapless browser playback.

## QA and deployment

- Python compilation passed for the harness, TTS service and test modules.
- `docker compose config --quiet` passed.
- `python -m unittest discover -s tests -p 'test_*.py' -v`: **47/47 passed**.
- Rebuilt and recreated only the On Air harness and Pocket TTS sidecar. Ollama and unrelated Docker projects were left running and untouched.
- Both updated containers became healthy. Live TTS health confirmed Pocket TTS 4.0.1 ready, English model, and Jane/Eve/Mary.
- SHA-256 checks confirmed deployed `/app/app.py` and `/app/tts_service.py` match local source.
- Gemma was explicitly unloaded; `/api/ps` showed no resident inference model.

## Architecture and remaining limitations

- One shared Gemma model, independent host prompts, a single CPU TTS worker, and next-turn text look-ahead. No HERDR service, second GPU TTS model, extra broker, or new orchestration layer was added.
- One host speaks at a time. The WebUI preloads complete WAVs and auto-advances after an initial Play gesture. This is full-WAV look-ahead, not first-PCM streaming.
- Local audience question/chat, donation, Super Chat and raid events are supported; authenticated Twitch/YouTube ingestion and moderation are not connected.
- TTS still auto-loads with the sidecar; authoritative TTS Load/Unload controls are pending.
- Browser-level gapless playback and subjective voice quality/accent/character fit are not verified. The assistant cannot hear the user's speakers.
- Read `REPRODUCE.md` to recreate the tested stack on another machine without committing model weights; read `handover.md` for full architecture, reference audits, historical tests and the latest Section 8H audition record.

## Next

Listen to the On-air queue and all three new voices. Confirm that Jane/Eve/Mary share the intended General American direction while remaining recognisably distinct, then assess pronunciation, warmth, clarity, pacing and audible transitions. Keep the current fast look-ahead pipeline unchanged unless listening reveals a specific problem. Add authoritative TTS Load/Unload controls during the next Runtime Control pass.

**SOP:** STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT.