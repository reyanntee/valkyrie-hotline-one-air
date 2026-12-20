# Current project status

**Project:** Valkyrie Hotline — On Air  
**Last updated:** 2026-12-21  
**Status:** Reference audit complete; all three voices now use female-coded presets; speech-clarity processing and continuous topic conversation are deployed. The Director generates the next host's text while the current host's CPU TTS job runs, and the WebUI has an auto-advancing on-air WAV queue. A real three-host exchange completed. Browser-level gapless listening is still awaiting user audition.

## Runtime

- WebUI: http://127.0.0.1:18780
- Ollama API: http://127.0.0.1:11435
- Project containers: harness, Ollama 0.40.24 and Pocket TTS 4.0.1; all healthy at final observation.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Gemma 4 E4B selected; Nemotron 3.5 Bolt E4B fallback. Gemma explicitly unloaded after the live audition; no inference model is resident.
- Pocket TTS is CPU-only (PyTorch 2.14.1+cpu), 2 CPU threads, isolated sidecar, ready. It auto-loads on sidecar startup; authoritative TTS Load/Unload controls remain outstanding.
- Voice map: Freya/Anna, Silmeria/Eve, Lenneth/Fantine. Speech processing: speech-clarity-v1.
- Final state: Trio stopped, Director stopped, stop_latched=true; TTS ready on CPU.

## Reference audit and architecture

- Read-only reference audit covered rexann-me/valkyriehotline, Project-Freya-Formerly-Luna, and herdr.
- HERDR provides the bounded three-role group-history/event coordination pattern; its continuous mode schedules bounded exchanges, and its stream inbox expects authenticated, verified, moderated events.
- Project Freya provides first-PCM streaming TTS with bounded queues and cancellation. Its GroupVoiceQueue is for incoming speech/ASR ordering, not trio host turn scheduling.
- On Air uses a smaller local pattern: one shared Gemma model, one serialized CPU TTS worker, and one-turn-ahead text generation. No HERDR services or Qwen/CUDA TTS model were added.
- Docker source is image-baked, not bind-mounted. Harness and TTS images were rebuilt/recreated so the container source now matches the host source by SHA-256. Ollama was not restarted.

## Trio conversation and audience events

- Director continues the saved episode topic while Trio is running.
- Local WebUI event types: audience question/chat, donation, Super Chat and raid. They are processed at host-turn boundaries and take priority over the next continuation turn.
- Important: these are local WebUI/API event submissions, not yet real Twitch/YouTube integrations. No authenticated chat/donation/raid connector is deployed.
- One host speaks at a time. The next host's text is generated while the current host's TTS synthesis runs; Pocket TTS itself remains single-flight.
- A single On-air audio player preloads new WAVs and auto-advances after one user-initiated Play. Per-turn players remain available for replay. This is full-WAV look-ahead, not true chunk-streamed TTS.
- Stop latches safe state and stops browser audio when a connected page accepts the command. In-flight Ollama requests stop at the next boundary, not by forced HTTP cancellation.
- Temporary audition lenses remain in use; persona drafts v1–v3 remain unapproved and unloaded.

## Live audition and measured timing

The fictional “market after dark” topic was used; no real budget, hours, schedule, traffic plan or resident opinions were assumed.

Three previous exchanges (nine host turns) remain in handover section 8E. The latest post-deployment live exchange generated Silmeria → Lenneth → Freya, with Eve → Fantine → Anna. All three WAV endpoints returned HTTP 200 with valid RIFF headers.

| Metric | Mean across latest three turns |
|---|---:|
| Text completion → TTS request start | 6.65 s |
| Text completion → full WAV ready | 17.31 s |
| TTS synthesis time | 10.65 s |
| Spoken audio duration | 14.11 s |
| TTS real-time factor | 1.334× |
| First PCM chunk | 299 ms |

The 6.65 s request-start average includes time queued behind the previous serialized TTS job. The 17.31 s audio-ready average includes that queue wait plus full WAV synthesis. Gemma's first request wall time was 45.18 s due to cold model/runner loading; subsequent host requests took 1.80 s and 1.56 s. Timing supports useful playback headroom, but does not prove a gapless browser handoff or subjective voice quality.

## QA and deployment

- Python compilation and inline WebUI JavaScript node --check: passed.
- docker compose config --quiet: passed.
- python -m unittest discover -s tests -p 'test_*.py' -v: **47/47 passed**, including the look-ahead concurrency regression and event-priority tests.
- All three containers healthy. Only harness and Pocket TTS were rebuilt/recreated; Ollama stayed running; no unrelated containers were touched.
- Gemma unloaded and /api/ps empty. Trio/Director stopped with safe-stop latch set.

## Next

The user needs to play the On-air audio queue once and listen to all three voices and the transitions. Browser audio requires an initial user gesture; actual no-gap playback and perceived clarity are not yet accepted. Next improvements should be based on listening feedback. Real platform event ingestion/moderation remains separate work. Add authoritative TTS Load/Unload controls when next working on Runtime Control.

Read **[handover.md](./handover.md)** for full references, event transcripts, metrics, Docker details, architecture and limitations. It remains the single source of truth.

**SOP:** STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT.

## Final live verification (2026-12-21)

A fresh controlled audience-question event completed three live host turns: Lenneth/Fantine → Freya/Anna → Silmeria/Eve. All three WAV endpoints returned HTTP 200 with valid RIFF/WAVE headers. TTS synthesis measured 9.00 s, 10.88 s and 9.37 s for 12.80 s, 15.84 s and 14.08 s of speech; first-audio timings were 138 ms, 128 ms and 127 ms. The event reached consumed status. Trio was stopped, the safe-stop latch verified, and Gemma explicitly unloaded using Runtime Control; no inference model remains resident. Pocket TTS is ready and all three containers are healthy.

The 47-test suite, Python compilation, inline WebUI JavaScript syntax check, and Docker Compose validation pass. Remaining acceptance is a user browser audition of the queue and audible turn transitions; gapless playback and production voice approval are not yet accepted. See [handover.md](./handover.md), Section 8G, for full measurements and limitations.
