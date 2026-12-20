# Valkyrie Hotline — On Air

Local-first, conversation-driven AI podcast runtime for three distinct hosts: Freya, Silmeria, and Lenneth. The goal is natural, mature, grammatically correct short dialogue—not maximum reasoning or autonomous research.

## Current phase

The local two-container foundation and WebUI are running. The two approved base-model candidates—Nemotron 3.5 Bolt E4B and Gemma 4 E4B—have completed the fixed seven-case suite and two matched five-turn shared-history scenarios. **Gemma 4 E4B (`gemma4:e4b`) is selected as the initial base model**; Nemotron remains installed as a fallback.

## Model comparison and selection

Across the two five-turn scenarios, Gemma averaged 84.25/100 on the manual weighted conversation rubric; Nemotron averaged 82.50/100. The 1.75-point gap is modest, but Gemma showed stronger callbacks, continuity, and social warmth. Pooled generation rates were effectively tied (66.39 vs 65.66 tokens/s). Gemma's mean cold load was about 11.3 seconds faster, and its first-turn GPU snapshots showed roughly 0.7–0.8 GiB more headroom. These are short controlled comparisons, not statistical proof or a peak-memory benchmark.

## Planned text polish

A small post-generation grammar/fluency stage is planned. It must preserve meaning, facts, host tone, and approximate length; make no substantive additions; retain both raw and polished text; and fail open to the original output. Start with deterministic cleanup and add a constrained same-model proofread pass only if real examples justify its extra latency. Do not add a second resident model on the 8 GB GPU.

Local WebUI: http://127.0.0.1:18780  
Local Ollama API: http://127.0.0.1:11435

## Important status distinction

The WebUI includes Overview, Live conversation, Model Lab, Episode topic, and Runtime control. Topic persistence, the Director input inbox, and Stop Trio safe-state latch work. The shared conversation core, active Director, Trio Start, detailed host personalities, authoritative model lifecycle controls, TTS, and text polish are still future implementation work.

## Handoff and development workflow

**[Read handover.md](./handover.md)** for the complete current implementation state, local deployment details, tested model outputs and metrics, known limitations, next tasks, and a short prompt for continuing in a new chat.

`handover.md` is the single source of truth for session handoffs. Update or replace it at the end of every work session so a new chat needs only a short prompt pointing to that file.

All implementation follows:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

Keep the deployment modular and local-first. Do not disturb other Docker projects, do not commit model weights or runtime data, and do not add unnecessary queues, brokers, vector databases, or agent frameworks.
