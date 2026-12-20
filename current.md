# Current project status

**Project:** Valkyrie Hotline — On Air  
**Status:** Local two-container foundation running; initial base model selected (`gemma4:e4b`). Two neutral base-model comparisons and three persona-guided five-turn tests completed.  
**Last updated:** 2026-12-20

## Current state

- Local WebUI: http://127.0.0.1:18780
- Project-specific Ollama API: http://127.0.0.1:11435
- Containers: `valkyrie-hotline-on-air-harness` and `valkyrie-hotline-on-air-ollama`; both healthy at final verification.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Only base-model candidates evaluated: `nemotron-3.5-bolt:e4b` and `gemma4:e4b`. Qwen 3.5 is excluded.
- The two neutral five-turn comparisons selected Gemma 4 E4B (84.25/100 vs Nemotron 82.50/100 average); Nemotron remains a fallback.
- Three Gemma persona-guided tests completed using local draft card sets v1–v3, with identical scenario/cues/settings for direct prompt iteration:
  - v4 / persona v1: mean 42.8 words per turn; quality 78.0/100; differentiation 4.3/5.
  - v5 / persona v2: mean 37.0 words per turn; lower-formality and evidence rules improved some phrasing but did not meet the 32-word target.
  - v6 / persona v3: mean 34.8 words per turn; quality 77.0/100; differentiation 4.2/5; only two of five turns met the 32-word maximum.
- Distinct perspectives remain evident: Freya brings a wider cultural/strategic lens, Silmeria considers practical constraints and use, and Lenneth focuses on human consequences and accessibility.
- Prompt-only word limits are not reliable for Gemma. Longer, more prescriptive persona prompts still produced outputs above the requested hard maximum, and sometimes introduced jargon.
- Local draft files: `personas/host_personas_v1.json`, `host_personas_v2.json`, and `host_personas_v3.json`. None are approved or loaded by the live application.
- Detailed v6 transcript and assessment: `tests/multiturn_scorecard_v6_persona.md`. Raw v4/v5/v6 result JSON/CSV remain local.
- Model-test settings: 4K context, batch 64, output cap 96, temperature 0.8, top_p 0.9, repeat penalty 1.05, thinking off. Each model stayed resident during turns 1–4 and unloaded after turn 5.
- WebUI has Overview, Live conversation, Model Lab, Episode topic, and Runtime control.
- Topic persistence, Director inbox input, and Stop Trio safe-state latch are implemented.
- Conversation core, Director consumption/routing, Trio Start, live persona-card loading, authoritative model controls, TTS, and text-polishing stage are not implemented.

## Next action

Review persona drafts v1–v3 with the user and confirm the preferred voices. Keep the distinct perspectives, but do not keep adding prompt prose to force a word count. Test a separate bounded commentary-length enforcement method (a smaller output budget or conditional same-model rewrite for overlong replies) and measure naturalness, meaning/fact preservation, latency and truncation risk. Only then approve/version the cards and integrate them into the live Context Builder and shared conversation core. Continue with the lightweight Director after that.

## Single source of truth for continuation

Read **[handover.md](./handover.md)** before doing implementation work. It contains the complete verified state, test settings/results, limitations, SOP, architecture constraints, model choice, persona-test outcome, and next tasks.

All changes must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**
