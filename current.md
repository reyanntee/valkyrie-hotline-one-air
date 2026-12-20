# Current project status

**Project:** Valkyrie Hotline — On Air  
**Status:** Local two-container foundation running; initial base model selected (gemma4:e4b). Two neutral base-model comparisons and three persona-guided five-turn tests completed. Conditional rewrite experiments v1/v2 completed locally; neither is approved for runtime integration.  
**Last updated:** 2026-12-20

## Current state

- Local WebUI: http://127.0.0.1:18780
- Project-specific Ollama API: http://127.0.0.1:11435
- Containers: valkyrie-hotline-on-air-harness and valkyrie-hotline-on-air-ollama; both healthy at final verification.
- Hardware: RTX 3060 8 GB, Ryzen 7 5800X, 32 GB RAM.
- Only base-model candidates evaluated: nemotron-3.5-bolt:e4b and gemma4:e4b. Qwen 3.5 is excluded.
- The two neutral five-turn comparisons selected Gemma 4 E4B (84.25/100 vs Nemotron 82.50/100 average); Nemotron remains a fallback.
- Three Gemma persona-guided tests completed using local draft card sets v1–v3. The cards remain unapproved and are not loaded by the live application.
- Prompt-only word limits are unreliable. v6 exceeded the 32-word ceiling on three of five turns under the original manual counting convention.
- Rewrite v1 used free paraphrase and inserted a new accessibility-review detail, so it was rejected.
- Rewrite v2 used extractive-only editing and rejected new/reordered words; however, an accepted Lenneth rewrite removed a distinct accessibility point. It is not safe for unattended use.
- Across v5/v6 source transcripts, v2 accepted 7 of 8 rewrite attempts, failed open on 1, and brought 9/10 final replies to 32 words or fewer. The final reply on the rejected candidate remained unchanged at 39 words.
- The isolated runner and 10 unit tests live locally: tests/run_rewrite_experiment.py and tests/test_rewrite_mechanism.py. Detailed measurements/review: tests/rewrite_mechanism_scorecard_v1_v2.md. Raw JSON/CSV remain local and are not committed.
- Topic persistence, Director inbox input, and Stop Trio safe-state latch are implemented.
- Conversation core, Director consumption/routing, Trio Start, live persona-card loading, authoritative model controls, and TTS are not implemented.

## Next action

Test a conservative meaning-coverage gate for shortening: preserve every distinct point, qualifier, concrete example, callback and useful question; if the candidate cannot safely fit within 32 words, fail open to the original. The current v1/v2 rewrite experiments must remain outside the live runtime. Review persona drafts v1–v3 with the user before approving production cards.

## Single source of truth for continuation

Read **[handover.md](./handover.md)** before doing implementation work. It contains the complete verified state, test settings/results, limitations, SOP, architecture constraints, model choice, persona tests, rewrite experiments and next tasks.

All changes must follow:

**STOP → DIAGNOSE → EDIT → SAVE → QA → RUN → OBSERVE → REPEAT**

README.md is the project overview; handover.md is the single source of truth for session continuation. Update handover.md at the end of each work session.
