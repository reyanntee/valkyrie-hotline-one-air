# Current project status

**Project:** Valkyrie Hotline — On Air  
**Last updated:** 2026-12-21  
**Status:** Shared Trio conversation, persistent transcript, lightweight Director, Start/Stop and per-turn Pocket TTS audio are implemented and live-tested. Three fictional listener cues produced nine spoken host turns. The refined third exchange is the best result so far (41 / 35 / 38 words) with clear callbacks and distinct perspectives, though some phrasing still needs naturalness tuning.

## Runtime

- WebUI: http://127.0.0.1:18780
- Ollama API: http://127.0.0.1:11435
- Project containers: harness, Ollama 0.40.24 and Pocket TTS 4.0.1 sidecar; all healthy at final observation.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Gemma 4 E4B selected; Nemotron 3.5 Bolt E4B fallback. At final state no inference model is resident.
- Pocket TTS runs CPU-only (PyTorch 2.14.1+cpu), two CPU threads, isolated sidecar; ready. Its model currently auto-loads at sidecar startup; Runtime Control TTS Load/Unload remains outstanding.
- Final runtime: Trio stopped, Director stopped, stop_latched=true; Pocket TTS ready on CPU.

## Trio conversation implementation

- Listener cues persist into data/incoming_events.json and the shared data/conversation.json transcript.
- Director consumes events, chooses host order by explicit mention (text order), simple relevance or rotation, and asks each host to build on the previous contribution. Hosts may pass if they have nothing new.
- One selected host is generated at a time through Gemma; each host's text is added to shared history, then synthesized with its Pocket TTS voice profile.
- Each host turn has a separate replayable WAV and full-utterance caption. Audio is sequential; no overlap or word-timed captions.
- Stop latches safe state and stops browser audio when a connected page accepts the command. It prevents later turns at the next inference/TTS boundary; it does not forcibly abort an in-flight Ollama HTTP request.
- Temporary audition lenses are used; persona drafts v1–v3 remain unapproved and are not loaded.

## Live audition results

Fictional “market after dark” episode. No real budget, hours, schedule, traffic plan or resident opinions were assumed.

| Exchange | Host order | Words per turn | Result |
|---|---|---:|---|
| Opening | Freya → Silmeria → Lenneth | 64 / 59 / 64 | Good perspective changes, but too long and somewhat formal |
| Directed follow-up | Silmeria → Lenneth → Freya | 75 / 63 / 51 | Strong callbacks, but still wordy and occasionally abstract |
| Refined prompt | Lenneth → Freya → Silmeria | 41 / 35 / 38 | Better pace, clear turn-to-turn links, concrete noise concern; some awkward wording remains |

The third exchange's listener cue mentioned Lenneth before Freya and Silmeria; Director followed that order. Its three WAVs:
- Lenneth / Marius: http://127.0.0.1:18780/api/preview/audio/3f17991b0a284d7fb3d88741a1ebf53c.wav
- Freya / Anna: http://127.0.0.1:18780/api/preview/audio/68c8d685ffe24b7e94b422ffc636505a.wav
- Silmeria / Eve: http://127.0.0.1:18780/api/preview/audio/468344f0220c4f88adc9dbff5f73da03.wav

Pocket TTS first-audio latency for these clips was 420 / 281 / 274 ms; real-time factor 1.188 / 1.181 / 1.233. User listening is still required to assess voice character and pronunciation. A fresh WebUI page may need one gesture via “Enable remote audio commands” before remote Play; the native audio player is always available.

## QA

- python -m unittest discover -s tests -p 'test_*.py' -v: 42/42 passed.
- Python compilation, docker compose config --quiet, and inline WebUI JS node --check: passed.
- Live tests confirmed three listener events consumed and nine host WAVs persisted.
- All three containers healthy; no unrelated containers touched. Gemma was unloaded at the end.

## Next

Ask the user to audition the three host clips. Review/approve persona cards before production activation. Continue focused naturalness tuning of phrases such as “activation” and “being plopped with vendors”. Add authoritative TTS model Load/Unload APIs and Runtime Control buttons. Keep 25–40 words as soft pacing guidance, not a cap, and do not add overlap until sequential exchanges sound natural.

Read **[handover.md](./handover.md)** for the full verified details, event transcripts, metrics, architecture and limitations. It remains the single source of truth.

**SOP:** STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT.
