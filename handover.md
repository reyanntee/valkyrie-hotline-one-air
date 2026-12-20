# Latest handover

**Handover date:** 2026-12-20  
**Project:** Valkyrie Hotline — On Air  
**Repository:** `reyanntee/valkyrie-hotline-one-air`

## Summary

Build a conversation-driven AI podcast system, not a smart/research-driven AI system.

There are three distinct AI hosts. They share one loaded conversational LLM but have separate personality cards and logical host contexts. The model should produce natural, mature, grammatically correct short dialogue—normally one or two sentences—not essays or robotic assistant responses.

Episode knowledge is supplied externally through a saved topic/briefing. The LLM is not expected to research everything or invent missing facts. Personality cards persist; topic information changes per episode.

## Hardware / environment

- Windows + Docker Desktop with WSL 2.
- NVIDIA RTX 3060, 8 GB VRAM.
- AMD Ryzen 7 5800X (8 cores / 16 threads).
- 32 GB system RAM.
- Balanced performance/quality target.
- Use direct NVIDIA GPU/CUDA passthrough for inference.
- Keep this project isolated from other Docker projects.

## Agreed architecture

Keep the initial deployment to two containers:

1. `llm-engine`: one quantized conversational model, direct GPU/CUDA access, local inference API.
2. `personality-harness`: Python application that serves the local WebUI, owns runtime control, loads personality/topic data, builds prompts, manages the three host contexts and the small director/turn-taking logic.

The WebUI is part of the harness; do not add a separate frontend container just for it at this stage. The harness calls the inference API directly. No application-level queue, broker, worker pool, Redis, vector database, or elaborate multi-agent orchestration. Keep only minimal turn coordination to prevent conflicting output; let the inference backend manage its own execution constraints.

## Local WebUI — core requirement

The local WebUI must be an **authoritative operator control panel**, not merely a status page. It must reflect and control actual runtime state through the harness.

### Runtime lifecycle controls

- Load and unload the configured LLM model.
- Load and unload the TTS model when TTS is introduced.
- Start and stop the trio.
- Display actual LLM/TTS loaded state, trio state, host activity, director/controller state, current topic, and runtime errors.
- Do not report success until the underlying operation has completed and its state has been observed.
- Use real backend lifecycle operations. If dynamic model unload is not supported, manage the inference process lifecycle rather than exposing a fake unload action.

### Global Stop Trio behavior

Stop Trio is an operator-level stop and takes precedence over autonomous host behavior. It must:
- Prevent all three hosts from starting new generations.
- Cancel active generation where the backend supports cancellation; otherwise prevent further output and safely terminate/stop the relevant operation.
- Stop the director/controller from initiating or coordinating additional turns.
- Stop pending TTS generation and speech playback when those features exist.
- Be safe to invoke repeatedly (idempotent).
- Require an explicit Start Trio action to resume.

Hosts remain autonomous in deciding whether to speak, react, ask, agree, disagree, or joke during normal operation. The director is only a small coordination/turn-taking controller and must never override the operator stop.

### Topic editor

The WebUI must include an input area to create/edit and save the current episode topic, including:
- Topic title.
- Topic briefing / information supplied to the hosts.
- Optional talking points, questions, sourced facts, confidence/verification notes, and guardrails as the topic-card schema evolves.

The saved topic card is the shared episode information source for all three hosts. Keep it separate from personality cards and conversation history. Updating the topic must not overwrite host personalities. Persist topic data locally.

## Mandatory edit SOP

Every agent/contributor follows:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

Pause before editing; inspect and diagnose the real issue; make the smallest direct change; save it; review and validate; run the affected component; inspect real outputs/logs; and repeat if observations show a problem. A simple hash/checksum check is enough for basic change detection. Do not over-engineer. Report what was actually tested and observed, and identify anything not verified.

## Model selection status

No model has been finally selected or tested on the target hardware. Selection should be based on short-turn conversational fluency, grammar, context-following, personality controllability, and actual VRAM/latency—not reasoning benchmarks. Do not equate quantized file size with total runtime VRAM use.

llama.cpp is a possible inference-server candidate, subject to validating the chosen model format, dynamic lifecycle controls, and direct GPU behavior.

## Prompt / data design

A host request should combine:
1. Shared podcast conversation instructions.
2. One host's personality card.
3. Current episode topic card and supplied research.
4. Recent shared conversation.
5. Latest message/event.
6. A concise one- or two-sentence response target.

Personality cards are stable, concise descriptions of each host's identity, traits, speaking style, and conversational behavior. Topic cards are episode-specific and distinguish sourced facts from opinions. Never invent statistics or present uncertain information as verified.

Tune prompts before considering model fine-tuning.

## Development sequence

1. Inspect the repository and existing code/conventions before implementation.
2. Define concise personality-card and topic-card schemas.
3. Build the minimal two-container Compose baseline with GPU passthrough.
4. Implement the harness API and local WebUI shell, with truthful runtime status.
5. Add authoritative LLM lifecycle controls and global Stop/Start Trio behavior, including director cancellation/disable semantics.
6. Add the topic editor and local persistence.
7. Implement prompt construction and an individual personality playground.
8. Add three host contexts and autonomous conversation with only minimal turn coordination.
9. Test naturalness, grammar, brevity, context retention, personality differentiation, repetition, stop behavior, and actual GPU/VRAM/latency.
10. Add TTS model lifecycle and voice output later; then revisit EN/JA/Simplified-ZH captions and synchronization.

## Deferred

TTS implementation and voice selection, translation/subtitle synchronization, long-term memory, automated research, vector databases, queues/brokers, and model fine-tuning remain deferred. However, the WebUI architecture must leave a clear place for future TTS load/unload controls.

## Handover caution

These are product and architecture decisions, not evidence of an implemented or tested runtime. Inspect current repository contents and conventions before coding. Do not claim a control works until the underlying behavior has been run and observed.
