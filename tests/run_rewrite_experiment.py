#!/usr/bin/env python3
"""Measure a conditional, single-pass same-model rewrite of overlong host replies.

This is an isolated experiment. It reads the v6 transcript, rewrites only replies
above the configured word ceiling, and fails open to the original on any rejected
or failed rewrite. It does not modify app.py or the live runtime.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FIXTURE = ROOT / "tests" / "multiturn_exchange_v6.json"
DEFAULT_SOURCE = ROOT / "data" / "multiturn_v6_results_20261220.json"
OLLAMA_URL_DEFAULT = "http://127.0.0.1:11435"
DEFAULT_MODEL = "gemma4:e4b"
CONTEXT_TOKENS = 4096
BATCH_TOKENS = 64
REWRITE_OUTPUT_TOKENS = 64
TEMPERATURE = 0.15
TOP_P = 0.9
REPEAT_PENALTY = 1.05
KEEP_ALIVE = "10m"
WORD_PATTERN = re.compile(r"(?u)\b[\w]+(?:[’'][\w]+)*(?:-[\w]+(?:[’'][\w]+)*)*\b")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def word_count(value: str) -> int:
    return len(WORD_PATTERN.findall(value or ""))


def normalized_words(value: str) -> list[str]:
    return [item.casefold().replace("’", "'") for item in WORD_PATTERN.findall(value or "")]


def is_word_subsequence(candidate: str, original: str) -> bool:
    """True only when candidate words are retained verbatim and in original order."""
    source_words = iter(normalized_words(original))
    return all(any(source_word == word for source_word in source_words)
               for word in normalized_words(candidate))


def candidate_rejection_reason(
    candidate: str,
    done_reason: str | None,
    output_tokens: int,
    output_cap: int,
    max_words: int,
    original: str | None = None,
) -> str | None:
    """Return None only when length, completion, and extractive checks pass."""
    if not isinstance(candidate, str) or not candidate.strip():
        return "empty_candidate"
    if (done_reason or "").lower() in {"length", "max_tokens", "token_limit"}:
        return "generation_cut_off"
    if output_cap > 0 and output_tokens >= output_cap:
        return "output_token_cap_reached"
    if word_count(candidate.strip()) > max_words:
        return "candidate_over_word_limit"
    if original is not None and not is_word_subsequence(candidate.strip(), original):
        return "non_extractive_rewrite"
    return None


def choose_final_text(
    original: str,
    candidate: str,
    done_reason: str | None,
    output_tokens: int,
    output_cap: int,
    max_words: int,
) -> tuple[str, str]:
    """Fail open: never replace the original unless the candidate passes checks."""
    reason = candidate_rejection_reason(
        candidate, done_reason, output_tokens, output_cap, max_words, original
    )
    if reason:
        return original, "fail_open_" + reason
    return candidate.strip(), "rewrite_mechanically_accepted"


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


def wait_for_unload(base_url: str, timeout: int = 60) -> list[str]:
    deadline = time.monotonic() + timeout
    last: list[str] = []
    while time.monotonic() < deadline:
        last = loaded_models(base_url)
        if not last:
            return last
        time.sleep(1)
    raise RuntimeError("Model unload was not confirmed; still loaded: " + ", ".join(last))


def unload_model(base_url: str, model: str) -> list[str]:
    current = loaded_models(base_url)
    if model not in current:
        return current
    api_json(base_url, "/api/generate", {"model": model, "keep_alive": 0}, timeout=45)
    return wait_for_unload(base_url, timeout=60)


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


def load_inputs(fixture_path: Path, source_path: Path, model: str) -> tuple[dict, dict, dict]:
    fixture_path = fixture_path.resolve()
    source_path = source_path.resolve()
    if ROOT.resolve() not in fixture_path.parents or ROOT.resolve() not in source_path.parents:
        raise RuntimeError("Fixture and source results must remain inside the project root")

    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    source = json.loads(source_path.read_text(encoding="utf-8"))
    if not source.get("completed"):
        raise RuntimeError("Source v6 results are not marked complete")
    if model not in source.get("models", {}):
        raise RuntimeError("Source results do not contain the selected model: " + model)

    transcript = source["models"][model].get("transcript", [])
    turns = fixture.get("turns", [])
    if len(transcript) != len(turns) or not transcript:
        raise RuntimeError("Fixture and source transcript must contain the same non-zero turn count")

    for planned, actual in zip(turns, transcript):
        if int(planned.get("turn", -1)) != int(actual.get("turn", -2)):
            raise RuntimeError("Turn numbering mismatch between fixture and source transcript")
        if str(planned.get("speaker", "")).casefold() != str(actual.get("speaker", "")).casefold():
            raise RuntimeError("Speaker mismatch between fixture and source transcript")
        if not str(actual.get("content", "")).strip():
            raise RuntimeError("Source transcript contains an empty reply")

    persona_file = fixture.get("persona_cards_file")
    if not persona_file:
        raise RuntimeError("The fixture must point to its local persona card file")
    persona_path = (fixture_path.parent / persona_file).resolve()
    if ROOT.resolve() not in persona_path.parents:
        raise RuntimeError("Persona card file must remain inside the project root")
    persona_doc = json.loads(persona_path.read_text(encoding="utf-8"))
    personas = persona_doc.get("personas")
    if not isinstance(personas, dict):
        raise RuntimeError("Persona card file is missing its personas object")
    fixture["_personas"] = personas
    fixture["_persona_shared_guidance"] = str(persona_doc.get("shared_guidance") or "")
    fixture["_persona_id"] = str(persona_doc.get("id") or "")
    fixture["_persona_status"] = str(persona_doc.get("status") or "unspecified")
    return fixture, source, persona_doc


def host_style(persona: dict) -> str:
    fields = (
        ("Identity", "core_identity"),
        ("Voice", "speech_style"),
        ("Perspective", "perspective"),
        ("Conversation behaviour", "conversation_behaviour"),
        ("Guardrails", "guardrails"),
    )
    return "\n".join(
        label + ": " + str(persona.get(key) or "")
        for label, key in fields
        if persona.get(key)
    )


def build_messages(
    fixture: dict,
    turn: dict,
    original: str,
    previous_turns: list[dict],
    persona: dict,
) -> list[dict]:
    system = (
        "You are a conservative copy editor shortening one already-written spoken podcast reply. "
        "This is EXTRACTIVE editing, not new writing. Produce a candidate of 22–30 words and "
        "NEVER more than 32 words. You may delete words, but every word you retain MUST appear "
        "verbatim in the original draft and in the same order. Do not substitute synonyms, "
        "rephrase nouns or verbs, add transitions, or borrow any new words from the episode notes "
        "or conversation history. Preserve the original stance, uncertainty, attribution, callback, "
        "and useful question. Remove generic openings, repeated setup, filler, and decorative "
        "phrases first. Keep key nouns, modifiers, negations, and modal/qualifying words that carry "
        "the point. If a safe extractive version under 32 words is not possible, return the original "
        "draft unchanged. Output only the spoken reply: no labels, quotes, markdown, explanation, "
        "or commentary.\n\n"
        "ACTIVE HOST STYLE (style only, never factual evidence):\n" + host_style(persona)
    )

    history_lines = []
    for item in previous_turns:
        history_lines.append(
            str(item.get("speaker", "Host")) + ": " + str(item.get("content", "")).strip()
        )
    history = "\n".join(history_lines) if history_lines else "(No earlier host replies.)"
    user = (
        "Episode: " + str(fixture["episode"].get("title", "")) + "\n"
        "Episode notes (the only source of episode facts):\n"
        + str(fixture["episode"].get("background_notes", "")) + "\n\n"
        "Recent conversation:\n" + history + "\n\n"
        "Current host: " + str(turn.get("speaker", "")) + "\n"
        "Current turn cue:\n" + str(turn.get("cue", "")) + "\n\n"
        "Original reply to shorten (preserve its intended meaning and voice):\n"
        + original.strip()
    )
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]


def rewrite_one(
    base_url: str,
    model: str,
    fixture: dict,
    turn: dict,
    original: str,
    previous_turns: list[dict],
    max_words: int,
    keep_alive: str | int,
) -> dict:
    speaker_key = str(turn.get("speaker", "")).casefold()
    persona = fixture["_personas"].get(speaker_key)
    if not isinstance(persona, dict):
        raise RuntimeError("Missing active host card for " + str(turn.get("speaker", "")))

    payload = {
        "model": model,
        "messages": build_messages(fixture, turn, original, previous_turns, persona),
        "stream": False,
        "think": False,
        "keep_alive": keep_alive,
        "options": {
            "temperature": TEMPERATURE,
            "top_p": TOP_P,
            "repeat_penalty": REPEAT_PENALTY,
            "num_ctx": CONTEXT_TOKENS,
            "num_batch": BATCH_TOKENS,
            "num_predict": REWRITE_OUTPUT_TOKENS,
        },
    }
    started = time.perf_counter()
    result = api_json(base_url, "/api/chat", payload, timeout=240)
    wall_seconds = time.perf_counter() - started
    message = result.get("message", {})
    candidate = message.get("content", "") if isinstance(message, dict) else ""
    candidate = candidate.strip() if isinstance(candidate, str) else ""
    prompt_tokens = int(result.get("prompt_eval_count") or 0)
    output_tokens = int(result.get("eval_count") or 0)
    prompt_eval_seconds = int(result.get("prompt_eval_duration") or 0) / 1_000_000_000
    generation_seconds = int(result.get("eval_duration") or 0) / 1_000_000_000
    load_seconds = int(result.get("load_duration") or 0) / 1_000_000_000
    total_seconds = int(result.get("total_duration") or 0) / 1_000_000_000
    done_reason = result.get("done_reason")
    final_text, decision = choose_final_text(
        original, candidate, done_reason, output_tokens, REWRITE_OUTPUT_TOKENS, max_words
    )
    return {
        "candidate": candidate,
        "candidate_word_count": word_count(candidate),
        "final_response": final_text,
        "final_word_count": word_count(final_text),
        "decision": decision,
        "done_reason": done_reason,
        "metrics": {
            "prompt_tokens": prompt_tokens,
            "output_tokens": output_tokens,
            "prompt_eval_seconds": round(prompt_eval_seconds, 4),
            "generation_seconds": round(generation_seconds, 4),
            "load_seconds": round(load_seconds, 3),
            "ollama_total_seconds": round(total_seconds, 4),
            "client_wall_seconds": round(wall_seconds, 4),
            "tokens_per_second": round(
                output_tokens / generation_seconds if generation_seconds > 0 else 0.0, 2
            ),
            "gpu_after_request": gpu_snapshot(),
        },
    }


def write_csv(path: Path, output: dict) -> None:
    fields = [
        "turn", "speaker", "original_words", "rewrite_attempted", "candidate_words",
        "final_words", "decision", "done_reason", "prompt_tokens", "output_tokens",
        "load_seconds", "prompt_eval_seconds", "generation_seconds",
        "client_wall_seconds", "tokens_per_second", "gpu_memory_used_mib",
        "gpu_memory_free_mib", "gpu_utilization_percent",
    ]
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for item in output["turns"]:
            metrics = item.get("metrics") or {}
            gpu = metrics.get("gpu_after_request") or {}
            writer.writerow({
                "turn": item["turn"],
                "speaker": item["speaker"],
                "original_words": item["original_word_count"],
                "rewrite_attempted": item["rewrite_attempted"],
                "candidate_words": item.get("candidate_word_count", ""),
                "final_words": item["final_word_count"],
                "decision": item["decision"],
                "done_reason": item.get("done_reason") or "",
                "prompt_tokens": metrics.get("prompt_tokens", ""),
                "output_tokens": metrics.get("output_tokens", ""),
                "load_seconds": metrics.get("load_seconds", ""),
                "prompt_eval_seconds": metrics.get("prompt_eval_seconds", ""),
                "generation_seconds": metrics.get("generation_seconds", ""),
                "client_wall_seconds": metrics.get("client_wall_seconds", ""),
                "tokens_per_second": metrics.get("tokens_per_second", ""),
                "gpu_memory_used_mib": gpu.get("memory_used_mib", ""),
                "gpu_memory_free_mib": gpu.get("memory_free_mib", ""),
                "gpu_utilization_percent": gpu.get("utilization_percent", ""),
            })


def run_experiment(
    base_url: str,
    model: str,
    fixture: dict,
    source: dict,
    output_path: Path,
    max_words: int,
    fixture_path: Path,
    source_path: Path,
) -> dict:
    status = api_json(base_url, "/api/version", timeout=10)
    tags = api_json(base_url, "/api/tags", timeout=15).get("models", [])
    installed = {item.get("name") for item in tags}
    if model not in installed:
        raise RuntimeError("Selected rewrite model is not installed: " + model)

    initial_loaded = loaded_models(base_url)
    if initial_loaded:
        raise RuntimeError(
            "Refusing to disturb an already-loaded model on the project Ollama server: "
            + ", ".join(initial_loaded)
        )

    planned_turns = fixture["turns"]
    source_transcript = source["models"][model]["transcript"]
    rewrites_needed = [
        index for index, item in enumerate(source_transcript)
        if word_count(str(item["content"])) > max_words
    ]
    result_doc = {
        "schema_version": 1,
        "experiment_id": "conditional-same-model-extractive-rewrite-v2",
        "created_at": utc_now(),
        "source_experiment_id": source.get("experiment_id"),
        "source_results": str(source_path.name),
        "fixture": str(fixture_path.name),
        "model": model,
        "ollama_version": status.get("version"),
        "method": {
            "strategy": "one conditional extractive rewrite call only when original exceeds max_words; otherwise pass through",
            "max_words": max_words,
            "target_words": "22–30",
            "rewrite_output_tokens": REWRITE_OUTPUT_TOKENS,
            "temperature": TEMPERATURE,
            "top_p": TOP_P,
            "repeat_penalty": REPEAT_PENALTY,
            "context_tokens": CONTEXT_TOKENS,
            "batch_tokens": BATCH_TOKENS,
            "fail_open": "Keep the original if the rewrite request errors, is empty, reaches its token cap, reports a cut-off, or remains over the word limit.",
            "extractive_gate": "Every candidate word must occur verbatim in the original and remain in the same order; new or rephrased words fail open.",
            "semantic_review": "Extractive word checks prevent additions but do not prove that deletions preserve every nuance; review the original and candidate side by side.",
            "persona_id": fixture.get("_persona_id"),
            "persona_status": str(fixture.get("_persona_status")) + "; used only as style reference for this isolated experiment.",
        },
        "turns": [],
        "errors": [],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rewrite_wall_total = 0.0
    cold_load_seconds = None
    abort_rewrites = False
    for index, (turn, original_item) in enumerate(zip(planned_turns, source_transcript)):
        original = str(original_item["content"]).strip()
        original_words = word_count(original)
        base_record = {
            "turn": int(turn["turn"]),
            "speaker": str(turn["speaker"]),
            "cue": str(turn.get("cue", "")),
            "original_response": original,
            "original_word_count": original_words,
            "rewrite_attempted": False,
            "candidate": None,
            "candidate_word_count": None,
            "final_response": original,
            "final_word_count": original_words,
            "decision": "pass_through_within_limit" if original_words <= max_words else "pending_rewrite",
            "done_reason": None,
            "metrics": {},
            "manual_review": {
                "meaning_preserved": None,
                "evidence_preserved": None,
                "voice_preserved": None,
                "fluency_score_1_to_5": None,
                "notes": "",
            },
        }

        if original_words <= max_words:
            result_doc["turns"].append(base_record)
            output_path.write_text(json.dumps(result_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(
                f"Turn {turn['turn']} {turn['speaker']}: {original_words} words -> pass-through",
                flush=True,
            )
            continue

        if abort_rewrites:
            base_record["decision"] = "fail_open_rewrite_skipped_after_prior_error"
            result_doc["turns"].append(base_record)
            output_path.write_text(json.dumps(result_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Turn {turn['turn']} {turn['speaker']}: fail-open; later calls skipped", flush=True)
            continue

        base_record["rewrite_attempted"] = True
        is_last_rewrite = index == rewrites_needed[-1]
        keep_alive: str | int = 0 if is_last_rewrite else KEEP_ALIVE
        previous_turns = [
            {"speaker": item["speaker"], "content": item["content"]}
            for item in source_transcript[:index]
        ]
        started = time.perf_counter()
        try:
            rewritten = rewrite_one(
                base_url, model, fixture, turn, original, previous_turns, max_words, keep_alive
            )
            rewrite_wall = time.perf_counter() - started
            rewrite_wall_total += rewrite_wall
            if cold_load_seconds is None:
                cold_load_seconds = rewritten["metrics"]["load_seconds"]
            base_record.update(rewritten)
            base_record["rewrite_attempted"] = True
            if base_record["decision"] == "rewrite_mechanically_accepted":
                print(
                    f"Turn {turn['turn']} {turn['speaker']}: {original_words} -> "
                    f"{base_record['final_word_count']} words | "
                    f"{base_record['metrics']['client_wall_seconds']:.3f}s",
                    flush=True,
                )
            else:
                print(
                    f"Turn {turn['turn']} {turn['speaker']}: {original_words} words | "
                    f"{base_record['decision']} | original retained",
                    flush=True,
                )
            if is_last_rewrite:
                wait_for_unload(base_url, timeout=60)
            else:
                resident = loaded_models(base_url)
                if model not in resident:
                    raise RuntimeError("Model was not resident after a keep-alive rewrite request")
        except Exception as exc:
            base_record["final_response"] = original
            base_record["final_word_count"] = original_words
            base_record["decision"] = "fail_open_request_error"
            base_record["error"] = f"{type(exc).__name__}: {exc}"
            result_doc["errors"].append({
                "turn": int(turn["turn"]),
                "error": base_record["error"],
                "occurred_at": utc_now(),
            })
            abort_rewrites = True
            print(
                f"Turn {turn['turn']} {turn['speaker']}: rewrite failed; original retained "
                f"({type(exc).__name__})",
                file=sys.stderr,
                flush=True,
            )

        result_doc["turns"].append(base_record)
        output_path.write_text(json.dumps(result_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    remaining = loaded_models(base_url)
    if remaining:
        try:
            remaining = unload_model(base_url, model)
        except Exception as exc:
            result_doc["errors"].append({
                "cleanup_error": f"{type(exc).__name__}: {exc}",
                "occurred_at": utc_now(),
            })
    result_doc["loaded_models_after_cleanup"] = remaining
    result_doc["unload_verified"] = not remaining

    attempted = [item for item in result_doc["turns"] if item["rewrite_attempted"]]
    accepted = [item for item in attempted if item["decision"] == "rewrite_mechanically_accepted"]
    pass_through = [item for item in result_doc["turns"] if not item["rewrite_attempted"] and item["decision"] == "pass_through_within_limit"]
    fail_open = [item for item in result_doc["turns"] if item["decision"].startswith("fail_open")]
    final_counts = [item["final_word_count"] for item in result_doc["turns"]]
    result_doc["summary"] = {
        "turns": len(result_doc["turns"]),
        "rewrites_needed": len(rewrites_needed),
        "rewrite_attempts": len(attempted),
        "mechanically_accepted_rewrites": len(accepted),
        "pass_through_turns": len(pass_through),
        "fail_open_turns": len(fail_open),
        "final_turns_within_word_limit": sum(1 for count in final_counts if count <= max_words),
        "final_turns_over_word_limit": sum(1 for count in final_counts if count > max_words),
        "original_total_words": sum(item["original_word_count"] for item in result_doc["turns"]),
        "final_total_words": sum(final_counts),
        "rewrite_wall_seconds_total": round(rewrite_wall_total, 3),
        "rewrite_wall_seconds_mean": round(
            statistics.mean(item["metrics"]["client_wall_seconds"] for item in attempted if item.get("metrics"))
            if any(item.get("metrics") for item in attempted) else 0.0,
            3,
        ),
        "added_wall_seconds_per_conversation_turn": round(rewrite_wall_total / len(result_doc["turns"]), 3),
        "cold_load_seconds": round(cold_load_seconds or 0.0, 3),
        "unload_verified": not remaining,
        "run_finished_at": utc_now(),
    }
    result_doc["completed"] = len(result_doc["turns"]) == len(planned_turns)
    result_doc["completed_at"] = utc_now()
    output_path.write_text(json.dumps(result_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_csv(output_path.with_suffix(".csv"), result_doc)
    return result_doc


def main() -> int:
    parser = argparse.ArgumentParser(description="Conditional same-model reply-shortening experiment")
    parser.add_argument("--url", default=OLLAMA_URL_DEFAULT, help="Project Ollama API URL")
    parser.add_argument("--model", default=DEFAULT_MODEL, choices=[DEFAULT_MODEL], help="Approved base model")
    parser.add_argument("--fixture", default=str(DEFAULT_FIXTURE), help="Matched v6 conversation fixture")
    parser.add_argument("--source-results", default=str(DEFAULT_SOURCE), help="Completed v6 source transcript")
    parser.add_argument("--output", default="", help="Output JSON path")
    parser.add_argument("--max-words", type=int, default=32, help="Maximum spoken words")
    args = parser.parse_args()

    if args.max_words < 1 or args.max_words > 100:
        parser.error("--max-words must be between 1 and 100")
    fixture, source, _ = load_inputs(Path(args.fixture), Path(args.source_results), args.model)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_path = Path(args.output).resolve() if args.output else ROOT / "data" / f"rewrite_v2_results_{stamp}.json"
    print(
        f"Experiment: conditional {args.model} rewrite | max {args.max_words} words | "
        f"{len(fixture['turns'])} source turns",
        flush=True,
    )
    print("No runtime integration; only over-limit turns will call Ollama.", flush=True)
    result = run_experiment(
        args.url, args.model, fixture, source, output_path, args.max_words,
        Path(args.fixture).resolve(), Path(args.source_results).resolve(),
    )
    summary = result["summary"]
    print(
        "Summary: "
        f"{summary['rewrite_attempts']} rewrite attempts, "
        f"{summary['mechanically_accepted_rewrites']} accepted, "
        f"{summary['pass_through_turns']} pass-through, "
        f"{summary['fail_open_turns']} fail-open, "
        f"{summary['final_turns_within_word_limit']}/{summary['turns']} within limit.",
        flush=True,
    )
    print(
        f"Rewrite wall time: {summary['rewrite_wall_seconds_total']:.3f}s total; "
        f"{summary['added_wall_seconds_per_conversation_turn']:.3f}s per conversation turn "
        "(including cold load)",
        flush=True,
    )
    print(f"Model unloaded: {summary['unload_verified']}", flush=True)
    print("JSON: " + str(output_path), flush=True)
    print("CSV: " + str(output_path.with_suffix(".csv")), flush=True)
    return 0 if result["completed"] and summary["unload_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())