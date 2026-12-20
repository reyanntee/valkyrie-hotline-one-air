#!/usr/bin/env python3
"""Run one matched five-turn conversation per model against the project's Ollama API.

Uses only the Python standard library. It never runs both candidate models at once.
The full generated transcript is resent on each turn; the model stays resident for
turns 1-4 and is unloaded by keep_alive=0 on turn 5.
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = Path(__file__).with_name("multiturn_exchange_v1.json")
OLLAMA_URL_DEFAULT = "http://127.0.0.1:11435"
EXPECTED_MODELS = ["gemma4:e4b", "nemotron-3.5-bolt:e4b"]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def api_json(base_url: str, path: str, payload: dict | None = None, timeout: int = 300) -> dict:
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = Request(
        base_url.rstrip("/") + path,
        data=body,
        headers={"Content-Type": "application/json"} if body is not None else {},
        method="POST" if body is not None else "GET",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama HTTP {exc.code} at {path}: {detail}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"Ollama request failed at {path}: {type(exc).__name__}: {exc}") from exc


def loaded_models(base_url: str) -> list[str]:
    data = api_json(base_url, "/api/ps", timeout=10)
    return sorted(
        item.get("name") or item.get("model") or ""
        for item in data.get("models", [])
        if item.get("name") or item.get("model")
    )


def gpu_snapshot() -> dict | None:
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used,memory.free,utilization.gpu",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5, check=True,
        )
        first = result.stdout.strip().splitlines()[0]
        used, free, utilization = [int(part.strip()) for part in first.split(",")]
        return {
            "memory_used_mib": used,
            "memory_free_mib": free,
            "utilization_percent": utilization,
        }
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None


def save_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def wait_for_residency(base_url: str, model: str, should_be_loaded: bool, timeout: int = 30) -> list[str]:
    deadline = time.monotonic() + timeout
    last: list[str] = []
    while time.monotonic() < deadline:
        last = loaded_models(base_url)
        if should_be_loaded and model in last:
            return last
        if not should_be_loaded and not last:
            return last
        time.sleep(1)
    expectation = "loaded" if should_be_loaded else "unloaded"
    raise RuntimeError(f"Model residency check timed out: expected {model} to be {expectation}; observed {last}")


def unload_model(base_url: str, model: str) -> list[str]:
    current = loaded_models(base_url)
    if model not in current:
        return current
    # Ollama's documented unload pattern: an empty generate request with keep_alive=0.
    api_json(base_url, "/api/generate", {"model": model, "keep_alive": 0}, timeout=30)
    deadline = time.monotonic() + 45
    last = current
    while time.monotonic() < deadline:
        last = loaded_models(base_url)
        if not last:
            return last
        time.sleep(1)
    raise RuntimeError(f"Could not confirm model unload after cleanup; still loaded: {last}")


def build_system_prompt(
    episode: dict,
    persona_card: dict | None = None,
    shared_persona_guidance: str = "",
    delivery_guidance: str = "",
) -> str:
    prompt = (
        "You are one of three co-hosts in a relaxed, lively conversational podcast. "
        "Speak in natural, fluent, grammatically correct spoken English, normally one "
        "or two concise sentences per turn. React to what the other hosts actually said, "
        "carry forward relevant details, and contribute a fresh thought rather than "
        "merely repeating or agreeing. Warmth, gentle humour, disagreement, and genuine "
        "follow-up questions are welcome when natural. Sound like people talking, not a "
        "report or an AI assistant. Use only facts in the episode notes. Do not invent "
        "names, numbers, outcomes, dates, causes, or plans. Distinguish confirmed facts "
        "from speculation and unknowns. Do not force a joke or a question into every turn. "
        "Do not output a speaker label, speaker name, role prefix, quotation marks, or "
        "stage directions; output only the words that should be spoken aloud.\n\n"
        f"Episode: {episode['title']}\n"
        f"Episode notes: {episode['background_notes']}"
    )
    if shared_persona_guidance:
        prompt += "\n\nShared host identity guidance (style only, not factual evidence): " + shared_persona_guidance
    if delivery_guidance:
        prompt += "\n\nShared spoken-commentary and evidence guidance: " + delivery_guidance
    if persona_card:
        interests = persona_card.get("optional_interests") or []
        prompt += (
            "\n\nACTIVE HOST CARD — "
            + str(persona_card.get("display_name") or persona_card.get("id") or "Current host")
            + "\nCore identity: " + str(persona_card.get("core_identity") or "")
            + "\nSpeech style: " + str(persona_card.get("speech_style") or "")
            + "\nPerspective: " + str(persona_card.get("perspective") or "")
            + "\nOptional interests (use only when relevant; never force them): "
            + "; ".join(str(item) for item in interests)
            + "\nConversation behaviour: " + str(persona_card.get("conversation_behaviour") or "")
            + "\nGuardrails: " + str(persona_card.get("guardrails") or "")
            + "\nTreat this card as identity and style guidance, not a source of episode facts."
        )
    return prompt


def run_exchange(base_url: str, model: str, fixture: dict, output: dict, output_path: Path) -> dict:
    turns = fixture["turns"]
    settings = fixture["settings"]
    episode = fixture["episode"]
    messages: list[dict] = [{"role": "system", "content": build_system_prompt(episode)}]
    records: list[dict] = []
    transcript: list[dict] = []
    conversation_started = time.monotonic()
    cold_load_seconds = None
    model_started_at = utc_now()

    for index, turn in enumerate(turns):
        speaker_key = str(turn.get("speaker", "")).strip().lower()
        persona_card = fixture.get("personas", {}).get(speaker_key)
        messages[0]["content"] = build_system_prompt(
            episode,
            persona_card=persona_card,
            shared_persona_guidance=fixture.get("persona_shared_guidance", ""),
            delivery_guidance=fixture.get("persona_delivery_guidance", ""),
        )
        messages.append({"role": "user", "content": turn["cue"]})
        is_final = index == len(turns) - 1
        keep_alive = settings["keep_alive_on_final_turn"] if is_final else settings["keep_alive_during_exchange"]
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "think": settings["thinking"],
            "keep_alive": keep_alive,
            "options": {
                "temperature": settings["temperature"],
                "top_p": settings["top_p"],
                "repeat_penalty": settings["repeat_penalty"],
                "num_ctx": settings["context_tokens"],
                "num_batch": settings["batch_tokens"],
                "num_predict": settings["output_tokens"],
            },
        }

        messages_sent_this_request = len(messages) - 1  # exclude the system instruction
        history_characters_sent = sum(len(item.get("content", "")) for item in messages[1:])
        client_started = time.perf_counter()
        result = api_json(base_url, "/api/chat", payload, timeout=300)
        client_wall_seconds = time.perf_counter() - client_started
        message = result.get("message", {})
        response_text = message.get("content", "") if isinstance(message, dict) else ""
        if not isinstance(response_text, str) or not response_text.strip():
            raise RuntimeError(f"{model} returned no text for turn {turn['turn']}")

        prompt_tokens = int(result.get("prompt_eval_count") or 0)
        output_tokens = int(result.get("eval_count") or 0)
        load_seconds = int(result.get("load_duration") or 0) / 1_000_000_000
        prompt_eval_seconds = int(result.get("prompt_eval_duration") or 0) / 1_000_000_000
        generation_seconds = int(result.get("eval_duration") or 0) / 1_000_000_000
        total_seconds = int(result.get("total_duration") or 0) / 1_000_000_000
        tokens_per_second = output_tokens / generation_seconds if generation_seconds > 0 else 0.0
        if index == 0:
            cold_load_seconds = load_seconds

        messages.append({
            "role": "assistant",
            "content": response_text.strip(),
        })
        transcript.append({
            "turn": turn["turn"],
            "speaker": turn["speaker"],
            "content": response_text.strip(),
        })

        if is_final:
            resident_after = wait_for_residency(base_url, model, False, timeout=60)
        else:
            resident_after = wait_for_residency(base_url, model, True, timeout=30)

        record = {
            "turn": turn["turn"],
            "speaker": turn["speaker"],
            "response": response_text.strip(),
            "variables": {
                "prompt_tokens": prompt_tokens,
                "output_tokens": output_tokens,
                "prompt_eval_seconds": round(prompt_eval_seconds, 4),
                "generation_seconds": round(generation_seconds, 4),
                "generation_tokens_per_second": round(tokens_per_second, 2),
                "model_load_seconds": round(load_seconds, 2),
                "client_wall_seconds": round(client_wall_seconds, 3),
                "ollama_total_seconds": round(total_seconds, 3),
                "history_messages_sent": messages_sent_this_request,
                "history_characters_sent": history_characters_sent,
                "model_resident_after_turn": model in resident_after,
                "loaded_models_after_turn": resident_after,
                "gpu_after_turn": gpu_snapshot(),
            },
        }
        records.append(record)
        output["models"][model]["turns"] = records
        output["models"][model]["transcript"] = transcript
        output["models"][model]["status"] = "running" if not is_final else "complete"
        save_json(output_path, output)

        print(
            f"  Turn {turn['turn']} ({turn['speaker']}): {response_text.strip()}",
            flush=True,
        )
        print(
            "    "
            f"prompt={prompt_tokens} tokens | output={output_tokens} tokens | "
            f"prompt_eval={prompt_eval_seconds:.3f}s | generation={generation_seconds:.3f}s | "
            f"{tokens_per_second:.2f} tok/s | load={load_seconds:.2f}s | "
            f"resident_after={model in resident_after}",
            flush=True,
        )

    wall_total = time.monotonic() - conversation_started
    total_output_tokens = sum(item["variables"]["output_tokens"] for item in records)
    total_prompt_tokens = sum(item["variables"]["prompt_tokens"] for item in records)
    total_generation_seconds = sum(item["variables"]["generation_seconds"] for item in records)
    total_prompt_eval_seconds = sum(item["variables"]["prompt_eval_seconds"] for item in records)
    turn_rates = [item["variables"]["generation_tokens_per_second"] for item in records]
    prompt_counts = [item["variables"]["prompt_tokens"] for item in records]
    output["models"][model]["summary"] = {
        "generated_turns": len(records),
        "cold_load_seconds": round(cold_load_seconds or 0.0, 2),
        "total_generation_seconds": round(total_generation_seconds, 3),
        "total_prompt_eval_seconds": round(total_prompt_eval_seconds, 3),
        "total_client_wall_seconds_including_residency_checks": round(wall_total, 2),
        "total_prompt_tokens_processed_across_requests": total_prompt_tokens,
        "total_output_tokens": total_output_tokens,
        "aggregate_generation_tokens_per_second": round(
            total_output_tokens / total_generation_seconds if total_generation_seconds else 0.0, 2
        ),
        "mean_turn_generation_tokens_per_second": round(statistics.mean(turn_rates), 2),
        "mean_turn_generation_seconds": round(
            statistics.mean(item["variables"]["generation_seconds"] for item in records), 3
        ),
        "first_turn_prompt_tokens": prompt_counts[0],
        "last_turn_prompt_tokens": prompt_counts[-1],
        "prompt_token_growth_first_to_last": prompt_counts[-1] - prompt_counts[0],
        "max_prompt_tokens_in_any_turn": max(prompt_counts),
        "resident_across_turns_1_to_4": all(
            item["variables"]["model_resident_after_turn"] for item in records[:-1]
        ),
        "unloaded_after_turn_5": not records[-1]["variables"]["model_resident_after_turn"],
        "run_started_at": model_started_at,
        "run_finished_at": utc_now(),
    }
    output["models"][model]["status"] = "complete"
    output["models"][model]["transcript"] = transcript
    save_json(output_path, output)
    return output["models"][model]


def write_metrics_csv(path: Path, output: dict) -> None:
    fields = [
        "model", "turn", "speaker", "prompt_tokens", "output_tokens",
        "prompt_eval_seconds", "generation_seconds", "generation_tokens_per_second",
        "model_load_seconds", "client_wall_seconds", "ollama_total_seconds",
        "history_messages_sent", "history_characters_sent", "model_resident_after_turn",
        "gpu_memory_used_mib", "gpu_memory_free_mib", "gpu_utilization_percent",
    ]
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for model, data in output["models"].items():
            for turn in data.get("turns", []):
                variables = turn["variables"]
                gpu = variables.get("gpu_after_turn") or {}
                writer.writerow({
                    "model": model,
                    "turn": turn["turn"],
                    "speaker": turn["speaker"],
                    "prompt_tokens": variables["prompt_tokens"],
                    "output_tokens": variables["output_tokens"],
                    "prompt_eval_seconds": variables["prompt_eval_seconds"],
                    "generation_seconds": variables["generation_seconds"],
                    "generation_tokens_per_second": variables["generation_tokens_per_second"],
                    "model_load_seconds": variables["model_load_seconds"],
                    "client_wall_seconds": variables["client_wall_seconds"],
                    "ollama_total_seconds": variables["ollama_total_seconds"],
                    "history_messages_sent": variables["history_messages_sent"],
                    "history_characters_sent": variables["history_characters_sent"],
                    "model_resident_after_turn": variables["model_resident_after_turn"],
                    "gpu_memory_used_mib": gpu.get("memory_used_mib", ""),
                    "gpu_memory_free_mib": gpu.get("memory_free_mib", ""),
                    "gpu_utilization_percent": gpu.get("utilization_percent", ""),
                })


def main() -> int:
    parser = argparse.ArgumentParser(description="Matched five-turn conversation comparison")
    parser.add_argument("--url", default=OLLAMA_URL_DEFAULT, help="Project Ollama API URL")
    parser.add_argument("--fixture", default=str(FIXTURE_PATH), help="Path to the exchange fixture JSON")
    parser.add_argument("--output", default="", help="Optional result JSON path")
    args = parser.parse_args()

    fixture_path = Path(args.fixture).resolve()
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    persona_file = fixture.get("persona_cards_file")
    if persona_file:
        persona_path = (fixture_path.parent / persona_file).resolve()
        if ROOT.resolve() not in persona_path.parents:
            raise RuntimeError("Persona card file must remain inside the project root")
        persona_document = json.loads(persona_path.read_text(encoding="utf-8"))
        if not isinstance(persona_document, dict) or not isinstance(persona_document.get("personas"), dict):
            raise RuntimeError("Persona card file must contain a personas object")
        fixture["personas"] = persona_document["personas"]
        fixture["persona_shared_guidance"] = str(persona_document.get("shared_guidance") or "")
        fixture["persona_delivery_guidance"] = str(persona_document.get("delivery_guidance") or "")
        fixture["persona_metadata"] = {
            "id": persona_document.get("id"),
            "status": persona_document.get("status"),
            "source_basis": persona_document.get("source_basis"),
            "file": str(persona_path.relative_to(ROOT.resolve())),
        }
        required_speakers = {str(turn.get("speaker", "")).strip().lower() for turn in fixture.get("turns", [])}
        missing = required_speakers.difference(fixture["personas"])
        if missing:
            raise RuntimeError("Missing persona cards for speakers: " + ", ".join(sorted(missing)))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_path = Path(args.output) if args.output else ROOT / "data" / f"multiturn_v1_results_{stamp}.json"
    csv_path = output_path.with_suffix(".csv")

    status = api_json(args.url, "/api/version", timeout=10)
    tags = api_json(args.url, "/api/tags", timeout=15).get("models", [])
    installed = {item.get("name") for item in tags}
    for model in EXPECTED_MODELS:
        if model not in installed:
            raise RuntimeError(f"Required comparison model is not installed: {model}")

    initial_loaded = loaded_models(args.url)
    if initial_loaded:
        raise RuntimeError(
            "Refusing to disturb an already-loaded model on the project Ollama server: "
            + ", ".join(initial_loaded)
        )

    output = {
        "schema_version": 1,
        "experiment_id": fixture["experiment_id"],
        "title": fixture["title"],
        "created_at": utc_now(),
        "ollama_version": status.get("version"),
        "api_url": args.url,
        "settings": fixture["settings"],
        "execution_order": fixture["models_execution_order"],
        "episode": fixture["episode"],
        "turn_plan": fixture["turns"],
        "method": fixture["design"],
        "persona_metadata": fixture.get("persona_metadata"),
        "persona_shared_guidance": fixture.get("persona_shared_guidance", ""),
        "persona_delivery_guidance": fixture.get("persona_delivery_guidance", ""),
        "personas": fixture.get("personas", {}),
        "models": {
            model: {"status": "pending", "turns": [], "transcript": [], "summary": {}}
            for model in fixture["models_execution_order"]
        },
        "errors": [],
    }
    save_json(output_path, output)

    print(f"Experiment: {fixture['title']}", flush=True)
    print(f"Ollama version: {status.get('version')}", flush=True)
    print(f"Five generated turns per model; settings: {fixture['settings']}", flush=True)
    print("Execution order: " + " -> ".join(fixture["models_execution_order"]), flush=True)

    for model in fixture["models_execution_order"]:
        print(f"\n=== {model}: five-turn exchange ===", flush=True)
        try:
            run_exchange(args.url, model, fixture, output, output_path)
        except Exception as exc:
            output["models"][model]["status"] = "failed"
            output["errors"].append({
                "model": model,
                "error": f"{type(exc).__name__}: {exc}",
                "occurred_at": utc_now(),
            })
            try:
                remaining = unload_model(args.url, model)
                output["models"][model]["cleanup_loaded_models"] = remaining
            except Exception as cleanup_exc:
                output["models"][model]["cleanup_error"] = str(cleanup_exc)
            save_json(output_path, output)
            write_metrics_csv(csv_path, output)
            print(f"FAILED {model}: {exc}", file=sys.stderr, flush=True)
            print(f"Partial result saved: {output_path}", file=sys.stderr, flush=True)
            return 1

        remaining = loaded_models(args.url)
        if remaining:
            raise RuntimeError(
                "A model remains loaded after a completed exchange; refusing to start the next model: "
                + ", ".join(remaining)
            )
        summary = output["models"][model]["summary"]
        print(
            f"Completed {model}: cold load {summary['cold_load_seconds']}s | "
            f"aggregate generation {summary['aggregate_generation_tokens_per_second']} tok/s | "
            f"5 turns | unload verified",
            flush=True,
        )

    output["completed"] = all(
        output["models"][model]["status"] == "complete"
        for model in fixture["models_execution_order"]
    )
    output["completed_at"] = utc_now()
    save_json(output_path, output)
    write_metrics_csv(csv_path, output)
    print(f"\nCompleted: {output['completed']}", flush=True)
    print(f"JSON results: {output_path}", flush=True)
    print(f"Per-turn variables CSV: {csv_path}", flush=True)
    return 0 if output["completed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())