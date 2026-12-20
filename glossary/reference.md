# Glossary and reference

## Core concepts

**Conversation-driven model**  
A model selected primarily for fluent, natural, context-aware dialogue and short spoken turns rather than broad knowledge or advanced reasoning.

**Personality harness**  
The lightweight application layer that loads host personality cards, combines them with episode context and recent conversation, sends requests to the shared LLM, and returns host responses.

**Personality card**  
Persistent, editable configuration describing one host's identity, traits, speaking style, conversational tendencies, and relationships. It is separate from episode content.

**Topic card**  
Episode-specific brief containing a topic, summary, discussion points, questions, and optionally researched facts with source provenance.

**Conversation context**  
The recent shared dialogue and current event needed to make the next response coherent. Each host receives an appropriately scoped view of this context.

**Shared inference server**  
One loaded LLM service that accepts requests from all three logical host sessions. The hosts remain separate through their prompts and request contexts.

**Prompt iteration**  
Changing and testing instructions or personality-card content without modifying model weights. This is the initial approach to shaping host behavior.

**Weight fine-tuning**  
Training or adapting model parameters using data. This is not the same as editing prompts and is not part of the initial scope.

**Direct GPU inference**  
Running model inference through the container's NVIDIA/CUDA access, keeping model execution on the GPU as far as available VRAM permits rather than routing through an unnecessary CPU-only path.

**Hash/checksum change check**  
A simple comparison of file content hashes to determine whether a prompt or configuration changed. This is sufficient for basic change detection; elaborate watcher or synchronization systems are not required.

## Initial architecture terms

- **Host / agent:** One of the three logical podcast personalities.
- **Room / chatroom:** Shared transcript/context through which hosts and, later, the audience interact.
- **Turn coordination:** Minimal runtime behavior to avoid conflicting host output. It does not decide what a host thinks.
- **Prompt playground:** A test interface for trying personality cards against repeatable conversation inputs.
- **Episode memory:** Episode-scoped topic and conversation summary.
- **Long-term memory:** Selected durable information from previous episodes, added only when useful.
- **Application-level queue:** A separate buffering/scheduling layer between the harness and inference engine. Not part of the initial design.

## Hardware reference

- **CPU:** AMD Ryzen 7 5800X, 8 cores / 16 threads.
- **GPU:** NVIDIA RTX 3060, 8 GB VRAM.
- **System memory:** 32 GB RAM.
- **Host OS/runtime:** Windows with Docker Desktop and WSL 2 Linux containers.

## Future media terms

- **TTS:** Text-to-speech synthesis. Planned to give each host a distinct voice.
- **Caption pipeline:** Produces and synchronizes English, Japanese, and Simplified Chinese captions from canonical host utterances.
- **Canonical utterance:** A single host message with a stable ID that can feed audio and caption outputs.

## Design reminders

- The model is expected to speak well, not know everything.
- External topic research supplies episode-specific knowledge.
- Personality and topic are independent inputs.
- Short, natural dialogue is the default.
- Prefer direct connections and simple checks.
- Do not add infrastructure without a demonstrated need.
