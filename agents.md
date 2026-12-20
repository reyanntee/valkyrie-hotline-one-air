# Agent and contributor guidance

## Project north star

Build a conversation-driven podcast with three distinct AI host personalities. Optimize for natural, mature, grammatically correct spoken dialogue—not maximum intelligence, broad factual knowledge, long-form reasoning, or essay writing.

The model is a conversational engine. It should usually produce one or two natural sentences, remain grounded in recent context, react to other speakers, and know when it has nothing useful to add.

## Mandatory edit workflow

Every agent or contributor making a project change must follow this sequence:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

1. **STOP:** Pause before editing. Do not make speculative or broad changes.
2. **DIAGNOSE:** Inspect the relevant files and current behavior. Identify the actual cause or exact requested change. Check nearby code and project instructions.
3. **EDIT:** Make the smallest direct change that solves the identified problem. Prefer connecting existing components directly over adding intermediary layers.
4. **SAVE:** Save the changed files and preserve the intended state. Use a simple content/hash check when useful to detect whether a file or configuration actually changed; do not build elaborate change-tracking infrastructure.
5. **QA:** Review the diff and check syntax, configuration, references, and likely regressions. Run focused tests where available.
6. **RUN:** Start or execute the affected component using the project's existing straightforward workflow.
7. **OBSERVE:** Inspect actual output, logs, runtime behavior, and resource use. Do not claim success based only on a successful edit or start command.
8. **REPEAT:** If the result is wrong or incomplete, return to STOP and repeat with the new evidence.

Report what was changed, what checks were run, what was observed, and anything not verified. Never claim a test or runtime check was performed when it was not.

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
- Runtime code may manage basic turn-taking, but should not dictate the substance of a host's opinion.
- Prefer direct connections and direct calls. Do not introduce queues, brokers, worker layers, or orchestration systems without a proven requirement.
- Use the GPU directly for model inference through the container's NVIDIA/CUDA access. Avoid unnecessary CPU detours or data copies where practical.

## Current hardware target

- Windows host using Docker Desktop with the WSL 2 backend.
- NVIDIA RTX 3060 with 8 GB VRAM.
- AMD Ryzen 7 5800X (8 cores / 16 threads).
- 32 GB system RAM.
- Balanced performance and quality.

Treat GPU memory as a constrained resource. Verify actual model and runtime memory needs; do not assume a model's advertised quantized file size equals total VRAM use.

## Initial implementation direction

Start with a minimal Docker Compose project:
1. One shared LLM inference service with direct GPU access.
2. One personality harness service.

The harness should load three personality cards, build prompts from shared instructions + personality card + topic card + recent conversation, and provide a simple test/chatroom interface. Make direct API calls to the inference service; let the inference backend handle the model's actual execution constraints. Do not add an application-level queue system.

Do not add TTS, translation, vector databases, Redis, external message brokers, worker queues, or elaborate agent frameworks to the first milestone.

## Documentation discipline

- Keep `current.md` accurate as the source of current project status and next steps.
- Update `handover.md` when handing work to a new session or contributor.
- Put stable terms and definitions in `glossary/reference.md`.
- Put durable project rules and the mandatory edit workflow in `instructions.md`.
- Keep this file focused on agent/contributor behavior.
