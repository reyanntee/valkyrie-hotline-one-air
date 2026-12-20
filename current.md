# Current project status

**Project:** Valkyrie Hotline — On Air  
**Status:** Architecture and scope definition; implementation has not yet been established in this handover.  
**Current milestone:** Define and build the minimal personality harness.

## Product direction agreed

The project is conversation-driven, not smart-driven.

The desired base model should be capable of:
- Mature, grammatically correct adult speech.
- Natural one- or two-sentence responses.
- Following recent conversational context.
- Reacting to other speakers in a believable way.
- Maintaining a distinct personality through prompting.

It does not need to be an expert researcher, a broad knowledge model, or a long-form essay generator. Episode knowledge can be supplied externally through pre-researched topic cards.

## Architecture agreed

- Three distinct AI podcast hosts.
- One shared loaded LLM model, with three independent logical host sessions/contexts.
- A simple personality harness that builds prompts and manages host contexts.
- Personality cards are persistent and separate from episode-specific topic cards.
- Recent shared conversation is included in prompt context.
- A shared room/chatroom carries host messages and, later, audience messages.
- Runtime coordination handles only basic turn-taking; no application-level queue system.
- The harness calls the inference API directly.
- Model inference should use the NVIDIA GPU directly through Docker GPU passthrough and CUDA-capable inference.

## Hardware and deployment target

- Windows host with Docker Desktop / WSL 2.
- NVIDIA RTX 3060, 8 GB VRAM.
- AMD Ryzen 7 5800X.
- 32 GB system RAM.
- Balanced performance and quality.
- Project should be isolated from existing Docker projects using its own Compose project, network, and volumes.

## Initial scope

Start with only two containers:
1. `llm-engine`: one shared quantized conversational model with direct GPU access, served through a local API.
2. `personality-harness`: Python application for loading cards, building prompts, managing three host contexts, and testing/chatroom interaction.

Connect the harness directly to the inference API. Do not add an application-level queue, broker, worker pool, or scheduling subsystem.

Do not add TTS, translation, vector search, Redis, external message brokers, file-watcher infrastructure, or elaborate agent frameworks in the first milestone.

## Change workflow

All implementation and editing must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

Use the smallest direct edit, perform focused QA, run the affected component, inspect actual behavior/logs, and repeat if needed. A simple hash/checksum is sufficient for a basic change check; do not over-engineer change tracking. See `instructions.md` for the full SOP.

## Model status

No final model has been benchmarked or locked in. Earlier discussion considered conversational 4B-class candidates and llama.cpp as an inference option, but model selection must be validated against the short-turn dialogue target and the RTX 3060 8 GB memory budget.

Do not treat a model's advertised quantized file size as its full runtime VRAM requirement. Test context/KV cache and actual inference behavior on GPU.

## Future requirements

- Spoken output language: English.
- Captions: English, Japanese, and Simplified Chinese.
- Three distinct TTS voice identities.
- These are later phases after text conversation quality is proven.

## What to do next

1. Inspect the existing repository structure and preserve any existing project conventions or implementation.
2. Define a concise personality-card schema and a separate topic-card schema.
3. Create the minimal two-container Compose setup with NVIDIA GPU access for the inference service.
4. Implement a prompt builder using shared instructions + personality card + topic card + recent conversation.
5. Add a small playground to test one host at a time with repeatable inputs.
6. Add three logical host sessions and a simple shared room with direct inference calls.
7. Evaluate grammar, naturalness, context retention, brevity, personality differentiation, and repetition before adding media features.

## Non-goals for the first milestone

- Maximum reasoning or factual benchmark performance.
- Built-in autonomous web research.
- Three separate model instances.
- Application-level queues, brokers, worker orchestration, or elaborate event infrastructure.
- Model weight fine-tuning.
- TTS and multilingual translation.
