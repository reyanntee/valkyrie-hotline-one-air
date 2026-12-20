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
- Runtime coordination handles turn-taking and resource scheduling without dictating dialogue content.

## Hardware and deployment target

- Windows host with Docker Desktop / WSL 2.
- NVIDIA RTX 3060, 8 GB VRAM.
- AMD Ryzen 7 5800X.
- 32 GB system RAM.
- Balanced performance and quality.
- Project should be isolated from existing Docker projects using its own Compose project, network, and volumes.

## Initial scope

Start with only two containers:
1. `llm-engine`: one shared quantized conversational model served through an API.
2. `personality-harness`: Python application for loading cards, building prompts, managing three host contexts, and testing/chatroom interaction.

Do not add TTS, translation, vector search, Redis, external message brokers, or elaborate agent frameworks in the first milestone.

## Model status

No final model has been benchmarked or locked in. Earlier discussion considered conversational 4B-class candidates and llama.cpp as an inference option, but model selection must be validated against the short-turn dialogue target and the RTX 3060 8 GB memory budget.

Do not treat a model's advertised quantized file size as its full runtime VRAM requirement. Test context/KV cache and concurrent request behavior.

## Future requirements

- Spoken output language: English.
- Captions: English, Japanese, and Simplified Chinese.
- Three distinct TTS voice identities.
- These are later phases after text conversation quality is proven.

## What to do next

1. Inspect the existing repository structure and preserve any existing project conventions or implementation.
2. Define a concise personality-card schema and a separate topic-card schema.
3. Create the minimal Docker Compose setup for the shared inference server and harness, isolated under this project.
4. Implement a prompt builder using shared instructions + personality card + topic card + recent conversation.
5. Add a small playground to test one host at a time with repeatable inputs.
6. Add three logical host sessions and a simple shared room.
7. Evaluate grammar, naturalness, context retention, brevity, personality differentiation, and repetition before adding media features.

## Non-goals for the first milestone

- Maximum reasoning or factual benchmark performance.
- Built-in autonomous web research.
- Three separate model instances.
- Model weight fine-tuning.
- TTS and multilingual translation.
- Complex distributed infrastructure.
