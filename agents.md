# Agent and contributor guidance

## Project north star

Build a conversation-driven podcast with three distinct AI host personalities. Optimize for natural, mature, grammatically correct spoken dialogue—not maximum intelligence, broad factual knowledge, long-form reasoning, or essay writing.

The model is a conversational engine. It should usually produce one or two natural sentences, remain grounded in recent context, react to other speakers, and know when it has nothing useful to add.

## Working principles

- Prefer the smallest capable conversational model that reliably constructs fluent adult speech and follows context.
- Use one shared model instance for three logically independent host personalities.
- Keep each host's personality instructions and conversation context separate.
- Keep personality definitions separate from episode/topic material.
- Supply researched topic briefs externally; do not require the base model to be the research engine.
- Keep the harness simple. Add components only when a demonstrated need justifies them.
- Use prompt iteration and saved prompt versions before considering weight fine-tuning.
- Do not invent facts or statistics. Preserve source provenance in topic material.
- The hosts may express opinions, disagree, joke, ask questions, and introduce related ideas while remaining recognizably distinct.
- Runtime code may manage scheduling, turn-taking, and resource limits, but should not dictate the substance of a host's opinion.

## Current hardware target

- Windows host using Docker Desktop with the WSL 2 backend.
- NVIDIA RTX 3060 with 8 GB VRAM.
- AMD Ryzen 7 5800X (8 cores / 16 threads).
- 32 GB system RAM.
- Balanced performance and quality.

Treat GPU memory as a constrained resource. Verify actual model and runtime memory needs; do not assume a model's advertised quantized file size equals total VRAM use.

## Initial implementation direction

Start with a minimal Docker Compose project:
1. One shared LLM inference service.
2. One personality harness service.

The harness should load three personality cards, build prompts from shared instructions + personality card + topic card + recent conversation, and provide a simple test/chatroom interface.

Do not add TTS, translation, vector databases, Redis, external message brokers, or elaborate agent frameworks to the first milestone.

## Documentation discipline

- Keep `current.md` accurate as the source of current project status and next steps.
- Update `handover.md` when handing work to a new session or contributor.
- Put stable terms and definitions in `glossary/reference.md`.
- Put durable project rules in `instructions.md`.
- Keep this file focused on agent/contributor behavior.
