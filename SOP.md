# Implementation SOP

Every implementation or repair follows this order:

1. **STOP** — halt the current change and avoid unrelated edits.
2. **DIAGNOSE** — inspect files, runtime state, dependencies, and the exact failure or requirement.
3. **EDIT** — make the smallest targeted change.
4. **SAVE** — persist the change and confirm the file/container state.
5. **QA** — run focused syntax, unit, API, and integration checks.
6. **RUN** — start or restart only the affected service.
7. **OBSERVE** — inspect logs, health, process state, and actual behavior.
8. **REPEAT** — return to diagnosis if any check fails.

Never claim a test passed unless its command and result were observed. Do not stop or recreate unrelated containers. Prefer reversible, minimal changes and preserve existing data.

## Model test rules

- Run only one model test at a time on the RTX 3060 8 GB.
- Use a matched context length, batch size, prompt, system instruction, and sampling settings when comparing models.
- Record model loading time separately from prompt processing and generation time.
- Keep cold-load time separate from warm-generation time.
- Preserve each model's native acceleration unless the purpose of the test is to benchmark acceleration itself.
- Keep the conversational test context bounded at 4K unless a measured use case requires 8K.
- Use short output caps for one- or two-sentence dialogue tests.
- Treat one prompt as a smoke test, not as a definitive model ranking. Test casual dialogue, follow-up continuity, and optional research excerpts before selecting a base model.
- Do not start TTS during base-model benchmarks; isolate GPU memory and timing.