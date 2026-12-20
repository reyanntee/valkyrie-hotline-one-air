# Latest handover

**Handover date:** 2026-12-20  
**Project:** Valkyrie Hotline — On Air  
**Repository:** `reyanntee/valkyrie-hotline-one-air`

## Summary

The core product decision is settled: build a conversation-driven podcast system, not a smart/research-driven AI system.

The system has three distinct host personalities, but they should share one loaded conversational LLM. Each host has its own personality card and independent conversation context. The model's job is to construct natural, mature, grammatically correct short dialogue—normally one or two sentences—not to supply all topic knowledge or produce paragraphs.

Episode-specific knowledge will be provided externally through pre-researched topic cards. Personality cards remain stable across episodes; topic cards change per episode.

## Hardware / environment

- Windows + Docker Desktop with WSL 2.
- NVIDIA RTX 3060, 8 GB VRAM.
- AMD Ryzen 7 5800X.
- 32 GB system RAM.
- Balanced performance/quality target.

Keep the project isolated from other Docker projects.

## Agreed first architecture

Two containers only:
- `llm-engine`: one quantized conversational model with direct NVIDIA GPU/CUDA access, exposed through a local API.
- `personality-harness`: lightweight Python application that loads personality/topic cards, constructs prompts, manages host contexts, and provides a simple test playground/shared room.

The harness calls the inference API directly. There is no application-level queue, broker, worker pool, or orchestration layer. Keep only the basic turn coordination needed to avoid conflicting host output. Let the inference backend manage its own execution constraints.

## Mandatory edit SOP

Every agent/contributor follows:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

Pause before editing; inspect and diagnose the real issue; make the smallest direct change; save it; review and validate; run the affected component; inspect real outputs/logs; and repeat if observations show a problem. A simple hash/checksum check is enough for basic change detection. Do not over-engineer. Report what was actually tested and observed, and identify anything not verified.

## Model selection status

No model has been finally selected or tested on the target hardware. Selection should be based on short-turn conversational fluency, grammar, context-following, personality controllability, and actual VRAM/latency—not reasoning benchmarks.

llama.cpp is a possible inference-server candidate, subject to validating the chosen model format and direct GPU behavior.

## Prompt design

A request should be composed from:
1. Shared podcast conversation instructions.
2. One host's personality card.
3. Current episode topic card and supplied research.
4. Recent shared conversation.
5. Latest message/event.
6. A concise one- or two-sentence response target.

Prompt iteration and versioning come before any weight fine-tuning.

## Next actions

1. Inspect repository contents and existing code before implementation.
2. Establish personality-card and topic-card schemas.
3. Build the minimal two-container Compose baseline with GPU passthrough for inference.
4. Implement prompt construction and an individual personality playground.
5. Add three host sessions and a simple shared room with direct inference calls.
6. Test personality differentiation and natural conversation.
7. Only after text quality is satisfactory, revisit TTS and EN/JA/Simplified-ZH captions.

## Deferred

TTS engine/voice selection, translation model, subtitle synchronization, long-term memory design, automated research, vector database, queues/brokers, and model fine-tuning are not first-milestone tasks.

## Handover caution

Do not mistake this documentation milestone for an implemented or tested runtime. The repository's existing code and conventions still need inspection before implementation work begins.
