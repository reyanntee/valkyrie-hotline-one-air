# Valkyrie Hotline — On Air

Local-first, conversation-driven AI podcast runtime for three distinct hosts: Freya, Silmeria, and Lenneth. The goal is natural, mature, grammatically correct short dialogue—not maximum reasoning or autonomous research.

## Current phase

The local two-container foundation and WebUI are running. The project is evaluating only two shared conversational base models: Nemotron 3.5 Bolt E4B and Gemma 4 E4B. Qwen 3.5 is excluded.

## First matched evaluations

The fixed seven-case suite produced 14 successful generations (seven per model). A separate true sequential five-turn shared-history exchange is complete for each model. In the corrected exchange, Gemma scored 85.5/100 and Nemotron 82.0/100 on the manual weighted quality rubric. Aggregate generation rates were nearly tied (65.14 vs 64.25 tokens/s); Gemma cold-loaded about 3.9 seconds faster. The quality gap is too small to lock the model, so the next step is a second five-turn scenario before selection.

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