# Reproducing Valkyrie Hotline — On Air

This document describes the tested local deployment as of **2026-12-21**. It is intended to let another machine recreate the same stack without copying model weights or local runtime history from the original computer.

The repository contains application source, Docker configuration, TTS code, persona drafts, test fixtures, test scripts, scorecards and project documentation. **Model weights, model caches, secrets, Ollama identity keys, live conversation data and generated WAV audio are intentionally not stored in Git.** Each machine downloads its own model files from the upstream providers.

## 1. Tested machine and prerequisites

The reference machine used:

- Windows with Docker Desktop and the WSL 2 backend.
- NVIDIA GeForce RTX 3060 with 8 GB VRAM.
- AMD Ryzen 7 5800X (8 cores / 16 threads).
- 32 GB system RAM.
- Docker Desktop with NVIDIA GPU access available to containers.

For another machine, install current NVIDIA drivers, Docker Desktop with WSL 2 integration, and verify that Docker can access the NVIDIA GPU before starting the stack. The exact reference hardware is a tested baseline, not a hard minimum. The 8 GB VRAM budget is the reason the project loads only one inference model at a time.

You also need Git, PowerShell, and a working internet connection for the initial container and model downloads. Repository access is required because this project repository is private.

## 2. Clone and prepare persistent directories

In PowerShell:

```powershell
git clone https://github.com/reyanntee/valkyrie-hotline-one-air.git
cd valkyrie-hotline-one-air

New-Item -ItemType Directory -Force data | Out-Null
New-Item -ItemType Directory -Force models/ollama | Out-Null
```

The empty directories are local persistence locations. They do not contain files in the repository:

- `data/` is bind-mounted into the harness for the topic, runtime state, incoming event queue, conversation history, preview records and generated WAV files.
- `models/ollama/` is bind-mounted into the Ollama container for downloaded model blobs and Ollama's machine-local identity files.
- The Docker named volume `pocket-tts-cache` stores Pocket TTS / Hugging Face model assets.

Do not copy the original machine's `models/ollama/id_ed25519` keypair to another computer. Ollama will create local identity files for the new machine.

## 3. Model sources and downloads

The application uses Ollama as its inference backend. The two approved model candidates are available from the official Ollama Library:

| Role | Exact Ollama model tag | Source | Recorded model digest | Approx. download size |
|---|---|---|---|---:|
| Selected default | `gemma4:e4b` | [Ollama Gemma 4 E4B](https://ollama.com/library/gemma4:e4b) | `dc35e8d9c6061baa6f0fa870975ab6932e2542b579b13ea0f199fa4bb7300c9c` | 6.58 GB |
| Fallback candidate | `nemotron-3.5-bolt:e4b` | [Ollama Nemotron 3.5 Bolt E4B](https://ollama.com/library/nemotron-3.5-bolt:e4b) | `69f2be39b309ade35ef04ee02507915f4cd839f6631e14425146cb6c9df3bd39` | 7.91 GB |

The digests above were read from the reference machine's Ollama `/api/tags` response on 2026-12-21. Model tags can be updated upstream. After downloading on a new machine, use `ollama list` and `/api/tags` to compare the actual digest. If a tag has moved, the tag still identifies the upstream download, but the downloaded weights may not be byte-for-byte identical to this checkpoint. Do not put model blobs in Git.

Start the stack first (Section 4), then download both candidates inside the dedicated Ollama container:

```powershell
docker exec valkyrie-hotline-on-air-ollama ollama pull gemma4:e4b
docker exec valkyrie-hotline-on-air-ollama ollama pull nemotron-3.5-bolt:e4b
docker exec valkyrie-hotline-on-air-ollama ollama list
```

Gemma 4 E4B is the selected live model. Nemotron 3.5 Bolt E4B is retained as the fallback and comparison candidate. The Runtime Control / Model Lab implementation unloads one model before loading another. **Do not try to keep both E4B models resident together on the 8 GB reference GPU.**

The selected Gemma digest on the reference machine corresponds to the Q4_K_M quantization shown by Ollama. The recorded Nemotron tag also reported Q4_K_M. The model tag, rather than a hand-managed GGUF file, is the supported download route for this deployment.

## 4. Build and start the Docker stack

The Compose file pins the service versions and resource settings. From the repository root:

```powershell
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

The first startup requires internet access. Docker builds the harness and Pocket TTS images, and Pocket TTS downloads its English model files into the named cache volume when its service starts.

The three services are:

| Service | Pinned image / package | Purpose | Host binding |
|---|---|---|---|
| `personality-harness` | `python:3.12-slim` base | Python HTTP harness and local WebUI | `127.0.0.1:18780 → 8000` |
| `ollama` | `ollama/ollama:0.40.24` | GPU inference and model management | `127.0.0.1:11435 → 11434` |
| `pocket-tts` | `python:3.12-slim` base; `pocket-tts==4.0.1` | CPU-only English speech synthesis | Internal Docker network only, port 8001 |

The harness API is available at [http://127.0.0.1:18780](http://127.0.0.1:18780). The Ollama API is bound to [http://127.0.0.1:11435](http://127.0.0.1:11435). Neither is exposed to the LAN by this Compose configuration. Pocket TTS is internal to the Compose network.

## 5. Exact TTS package and voice configuration

The TTS sidecar build pins:

- Python base image: `python:3.12-slim`.
- CPU-only PyTorch: `torch==2.14.1+cpu`, installed from the official PyTorch CPU wheel index.
- Tokenizers compatibility pin: `tokenizers==0.23.3`.
- TTS: `pocket-tts==4.0.1`.
- Sample rate: 24,000 Hz from the model.
- CPU threads: 2; inter-op threads: 1.
- Container resource limit: 2 CPUs and 2 GiB RAM, with no GPU assignment.
- Model language: explicitly loaded as `TTSModel.load_model(language="english")`.

Pocket TTS upstream documentation and releases:

- [Kyutai Pocket TTS source and voice catalogue](https://github.com/kyutai-labs/pocket-tts)
- [Pocket TTS v4.0.1 release](https://github.com/kyutai-labs/pocket-tts/releases/tag/v4.0.1)
- [Pocket TTS model files on Hugging Face](https://huggingface.co/kyutai/pocket-tts)

The deployed English audition voice mapping is:

| Host | Pocket TTS voice preset |
|---|---|
| Freya | `jane` |
| Silmeria | `eve` |
| Lenneth | `mary` |

These three presets are listed as English voices by Pocket TTS. The English language-model setting guarantees the selected synthesis language; it does **not** guarantee a specific regional accent. The General American direction is an audition intention and must be confirmed by listening on the target machine. Voice licensing/attribution requirements should be checked against Kyutai's current voice documentation before public or commercial distribution.

A conservative `speech-clarity-v1` audio pass is applied after generation. It reduces low-frequency rumble, adds restrained presence, catches occasional peaks and levels the output while preserving headroom.

## 6. Inference and generation options

The reference configuration uses one shared inference model for the three host prompts. It does not start a separate model instance per persona.

The live Trio / Director generation request uses:

| Option | Value |
|---|---:|
| Model | `gemma4:e4b` |
| Context (`num_ctx`) | 4096 |
| Batch (`num_batch`) | 64 |
| Maximum output (`num_predict`) | 96 tokens |
| Temperature | 0.82 |
| Top-p | 0.90 |
| Repeat penalty | 1.05 |
| Thinking | Disabled (`think: false`) |
| Keep alive after request | `5m` |
| Request timeout | 240 seconds |

Single-turn voice preview uses the same context/batch settings, with `num_predict=64` and temperature `0.80`; top-p and repeat penalty remain `0.90` and `1.05`.

The Model Lab comparison harness uses a 4096-token context, batch 64, output cap 64, temperature 0.80, top-p 0.90 and repeat penalty 1.05. The saved comparison suite and scorecards are included under `tests/`.

The Docker Compose resource settings are also part of the tested configuration:

- Harness: 1 CPU, 512 MB memory, 1 GB memory+swap limit.
- Pocket TTS: 2 CPUs, 2 GB memory, 3 GB memory+swap limit.
- Ollama: 6 CPUs, 12 GB memory, 16 GB memory+swap limit, `gpus: all`.
- Ollama cloud features disabled with `OLLAMA_NO_CLOUD=true`.

## 7. Verify the recreated stack

Wait for all three services to report healthy:

```powershell
docker compose ps
Invoke-RestMethod http://127.0.0.1:18780/api/status | ConvertTo-Json -Depth 8
Invoke-RestMethod http://127.0.0.1:11435/api/tags | ConvertTo-Json -Depth 6
```

The expected status is:

- Harness service ready.
- Pocket TTS ready on CPU, engine version 4.0.1, speech processing `speech-clarity-v1`, voice map Freya/Jane, Silmeria/Eve, Lenneth/Mary.
- Ollama version 0.40.24 with `gemma4:e4b` and `nemotron-3.5-bolt:e4b` listed as available.
- Inference models may be unloaded until Trio or Model Lab needs one.

Open the WebUI at [http://127.0.0.1:18780](http://127.0.0.1:18780). Browser audio needs an initial user Play gesture before automatic queue playback can proceed.

## 8. Run the automated tests

The Python harness and tests use the Python standard library. On a machine with Python 3.12 installed, from the repository root:

```powershell
python -m py_compile app.py dev_adapter.py tts/tts_service.py tests/test_conversation_runtime.py tests/test_dev_adapter.py tests/test_model_lifecycle.py tests/test_preview_and_dev_adapter.py tests/test_rewrite_mechanism.py
python -m unittest discover -s tests -p "test_*.py" -v
```

The checkpoint baseline completed **47/47 tests** on 2026-12-21, in addition to Python compilation and `docker compose config --quiet`. The tests cover shared host history, Director routing and priority, continuous topic turns, one-turn-ahead text/TTS concurrency, event handling, lifecycle controls, preview audio and speech sanitization. Test output and machine-specific Model Lab result JSON/CSV are intentionally not committed; fixtures, runners and manual scorecards are included.

## 9. Data, backups and safe shutdown

- Back up `data/` separately if you want to preserve the current episode, topic, transcript, runtime settings and generated WAVs. These are machine-specific runtime data and are not part of the source checkpoint.
- Back up model weights separately only if you want to avoid downloading them again. They are deliberately not in this repository.
- `docker compose down` stops and removes the containers but preserves the bind-mounted data/model directories and the Pocket TTS named cache volume.
- Avoid `docker compose down -v` unless you intentionally want to delete the Pocket TTS cache volume as well.
- Do not expose the WebUI, harness API or Ollama API to a network without adding authentication and performing a separate security review.

## 10. Current project boundaries

Included and working at the checkpoint:

- Local WebUI and topic editor.
- Three logical hosts with distinct temporary audition delivery lenses.
- Shared conversation history and Director turn selection.
- Local audience-question/chat, donation, Super Chat and raid event inputs.
- Start/Stop safe-state behavior.
- One-turn-ahead text generation while current CPU TTS synthesis runs.
- Preloaded full-WAV on-air queue, auto-advance and per-turn replay.
- Model load/unload controls for inference.
- Pocket TTS English audition presets and speech-clarity processing.

Still future work or requiring user acceptance:

- Real Twitch/YouTube event ingestion, authentication and moderation.
- Authoritative TTS model Load/Unload controls in Runtime Control.
- Actual browser-level gapless playback acceptance.
- User approval of Jane/Eve/Mary accent, clarity and persona fit.
- Persona cards v1-v3 are drafts; the live runtime currently uses compact temporary audition lenses, not those draft files as production profiles.

For the detailed project history, design constraints, reference audit and live test records, read [handover.md](handover.md). The agent workflow is documented in [agents.md](agents.md), [instructions.md](instructions.md) and [SOP.md](SOP.md).