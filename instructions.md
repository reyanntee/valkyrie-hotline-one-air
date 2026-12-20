# Project instructions

## Product goal

Create a local-first podcast runtime for three distinct AI hosts. The system is conversation-driven, not intelligence-driven.

The primary quality target is natural spoken interaction:
- Mature, grammatically correct English.
- Usually one or two sentences per turn.
- Context-aware reactions to the immediately preceding discussion.
- Distinct voices in personality and conversational behavior.
- Natural agreement, disagreement, questions, humor, observations, and occasional topic transitions.
- No forced participation when a host has nothing worthwhile to contribute.

Do not optimize primarily for encyclopedic knowledge, complex reasoning, coding ability, or long answers.

## Mandatory change workflow

All agents and contributors must follow this exact workflow for edits and implementation work:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

- **STOP:** Pause before changing anything. Avoid speculative edits.
- **DIAGNOSE:** Inspect the relevant source, configuration, and current behavior. Find the actual cause or define the requested change clearly.
- **EDIT:** Make the smallest direct change that addresses the diagnosis. Reuse existing components and connect them directly where practical.
- **SAVE:** Save the change. A simple hash/checksum comparison is sufficient when a change check is needed; do not add complex tracking or watcher systems for this.
- **QA:** Review the diff. Check syntax, configuration, references, and likely regressions. Run focused tests or validation.
- **RUN:** Execute the affected application or component using the simplest existing command.
- **OBSERVE:** Inspect real logs, outputs, runtime behavior, and resource usage. A successful save or process start alone is not proof of correctness.
- **REPEAT:** If observations reveal a problem, return to STOP, diagnose using the new evidence, and repeat the cycle.

For every task, state what changed and which QA/run/observation steps were actually completed. Explicitly state what remains unverified. Never fabricate test results.

## Knowledge and topic handling

The model does not need to internally know everything about an episode. Episode material is supplied through a separate topic card, ideally prepared from pre-researched sources.

A topic card may contain:
- Episode title and summary.
- Talking points and open questions.
- Researched facts with source URLs and provenance.
- Confidence/verification labels.
- Guardrails such as not inventing statistics or presenting opinions as facts.

Hosts should discuss and interpret the supplied material naturally. They should not fabricate supporting facts. Preserve source references so claims can be checked.

## Prompt composition

Use a small, predictable prompt structure:

1. Shared system instructions.
2. The selected host's personality card.
3. Episode topic card / supplied research context.
4. Recent shared conversation context.
5. The latest event or message.
6. A short response instruction (normally one or two sentences).

Keep the universal instructions consistent across hosts. Personality cards should provide the differences. Avoid bloated prompts, repeated rules, and unnecessary biographies.

## Personality cards

Personality cards are persistent character configuration. They should be concise, editable, versionable, and testable. Initial fields may include:
- Stable ID and display name.
- Role.
- Core personality traits.
- Speaking style (tone, humor, directness).
- Conversation tendencies (initiative, questions, disagreement, response length).
- Relationships with the other hosts.
- A short list of behavioral instructions.

Do not invent the three hosts' actual identities or traits before they are designed. Example cards in documentation are illustrative only.

## Topic cards

Topic cards are episode-specific and must remain separate from personality cards. Topic changes must not require rewriting host identities.

Keep researched facts distinct from discussion prompts and opinions. Retain source URLs and verification status where available.

## Shared model and GPU execution

Use one loaded model with independent request contexts for the three hosts. Each host has its own personality prompt and conversation state. Do not load three copies of the same model.

The inference service should use the NVIDIA GPU directly through Docker GPU passthrough and the backend's CUDA support. Keep model weights resident on the GPU as far as the 8 GB VRAM budget permits; choose quantization/context settings based on measured memory use. Do not route inference through an unnecessary CPU-only service or introduce needless copies.

The harness should call the inference API directly. Do not add an application-level queue, broker, worker pool, or scheduling subsystem. Keep only the minimal turn coordination needed to avoid conflicting host output. If the inference backend itself serializes or limits concurrent generation, accept that behavior initially rather than building a separate queue around it.

## Development approach

- Start with a personality harness and prompt playground.
- Test each host independently using identical prompts/topics to measure differentiation.
- Save prompt versions and allow rollback.
- Then test the three-host shared room and autonomous participation.
- Add persistence only as needed for the first useful experience.
- Defer TTS and multilingual captions until text conversation quality is acceptable.

## Simplicity and scope control

Prefer direct connections, direct API calls, and small Python functions. Keep the implementation easy to inspect and debug.

Do not introduce a vector database, Redis, external message broker, application-level queue, worker orchestration, complex multi-agent framework, separate model per host, or weight fine-tuning without a concrete measured requirement.

A simple hash/checksum check is enough for detecting whether a prompt card, configuration, or file changed when that check is useful. Do not build elaborate file watchers, state synchronization, or change-detection machinery.

Prompt iteration is not model fine-tuning. Treat actual weight fine-tuning as a later, separate decision supported by collected examples and evaluation results.

## Local deployment

Target Docker Desktop on Windows with WSL 2 and NVIDIA GPU support. Keep this project isolated with its own Compose project, network, and volumes. Do not modify or depend on unrelated Docker projects.

Host hardware target: Ryzen 7 5800X, RTX 3060 8 GB VRAM, 32 GB system RAM.

## Future media requirements

The eventual spoken language is English. The planned caption languages are English, Japanese, and Simplified Chinese. TTS should provide a distinct voice identity for each host. These are future phases, not requirements for the initial text-only harness.
