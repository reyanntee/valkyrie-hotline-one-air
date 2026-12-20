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
- `llm-engine`: one quantized conversational model, exposed through a local API, with three logical request slots/contexts.
- `personality-harness`: lightweight Python application that loads personality/topic cards, constructs prompts, manages host contexts, and provides a simple test playground/shared room.

Use simple async primitives and an internal room/event abstraction. Avoid premature infrastructure.

## Model selection status

No model has been finally selected or tested on the target hardware. Earlier candidates were discussed, but selection should be based on short-turn conversational fluency, grammar, context-following, personality controllability, and actual VRAM/latency under three logical sessions—not reasoning benchmarks.

llama.cpp is a reasonable initial inference-server candidate, subject to validating the chosen model format and concurrency behavior.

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

1. Inspect repository contents before changing implementation.
2. Establish personality-card and topic-card schemas.
3. Build the two-container Compose baseline.
4. Implement prompt construction and an individual personality playground.
5. Add three host sessions and shared room behavior.
6. Test personality differentiation and natural conversation.
7. Only after text quality is satisfactory, revisit TTS and EN/JA/Simplified-ZH captions.

## Deferred

TTS engine/voice selection, translation model, subtitle synchronization, long-term memory design, automated research, vector database, and model fine-tuning are not first-milestone tasks.

## Handover caution

Do not mistake this documentation milestone for an implemented or tested runtime. The repository's existing code and conventions still need inspection before implementation work begins.
