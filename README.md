# Valkyrie Hotline — On Air

Local-first, conversation-driven AI podcast runtime for three distinct hosts: Freya, Silmeria, and Lenneth. The goal is natural, mature, grammatically correct short dialogue—not maximum reasoning or autonomous research.

## Current phase

The local two-container foundation and WebUI are running. The project is evaluating only two shared conversational base models:

- Nemotron 3.5 Bolt E4B
- Gemma 4 E4B

Qwen 3.5 is excluded from this project's current model comparison.

## First matched conversational evaluation

The first fixed seven-case suite is complete: 14 successful generations, seven for each model. Average generation throughput was 48.28 tokens/s for Nemotron and 60.54 tokens/s for Gemma; average cold load was 58.74 s and 52.06 s respectively. Initial qualitative observations show different strengths, but there is no final model winner yet. The next evaluation pass will use more prompt variants and a true sequential 3–5-turn exchange.

Local WebUI: http://127.0.0.1:18780  
Local Ollama API: http://127.0.0.1:11435

## Important status distinction

The WebUI includes Overview, Live conversation, Model Lab, Episode topic, and Runtime control. Topic persistence, the Director input inbox, and Stop Trio safe-state latch work. The shared conversation core, active Director, Trio Start, detailed host personalities, authoritative model lifecycle controls, and TTS are still future implementation work.

## Handoff and development workflow

**[Read handover.md](./handover.md)** for the complete current implementation state, local deployment details, tested model outputs and metrics, known limitations, next tasks, and a short prompt for continuing in a new chat.

`handover.md` is the single source of truth for session handoffs. Update or replace it at the end of every work session so a new chat needs only a short prompt pointing to that file.

All implementation follows:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

Keep the deployment modular and local-first. Do not disturb other Docker projects, do not commit model weights or runtime data, and do not add unnecessary queues, brokers, vector databases, or agent frameworks.