"""Check and resume the mechanical hypothesis ledger using only the standard library."""

import argparse
from datetime import date
from hashlib import sha256
import json
import math
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
ATTEMPT = rf"(\d{{4}}-\d{{2}}-\d{{2}})-([0-9]{{2}})-{SLUG}"
MODES = {"literature", "analytic", "synthetic", "public-data", "private-analysis", "physical"}
DECISIONS = {
    "positive": {"advance", "retest"},
    "negative": {"drop", "retest"},
    "inconclusive": {"retest", "blocked"},
    "invalid": {"retest", "blocked"},
    "blocked": {"blocked"},
}
HEADINGS = ["Scope and provenance", "Method and quality checks", "Results", "Decision and next action"]
STAGES = ("scan", "plan", "test", "review", "whole-turn")
COUNTS = ("input_tokens", "output_tokens", "cached_input_tokens", "reasoning_output_tokens")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def record(path):
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    require(isinstance(value, dict), f"{path.name} must contain one JSON object")
    return value


def fields(value, names):
    for name in names.split():
        require(isinstance(value.get(name), str) and value[name].strip() not in ("", "TODO"),
                f"missing or unfinished text field: {name}")


def fingerprint(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return sha256(canonical.encode("utf-8")).hexdigest()


def repo_file(root, name):
    require(isinstance(name, str) and name and "\\" not in name, "use repository-relative paths with /")
    relative = PurePosixPath(name)
    require(relative.parts and not relative.is_absolute() and not PureWindowsPath(name).drive
            and ".." not in relative.parts, f"path escapes the repository: {name}")
    path = (root / name).resolve()
    require(path.is_relative_to(root) and path.is_file(), f"missing or external file: {name}")
    require(path.relative_to(root).parts[0] not in {"data", ".git"}, f"private path in shared record: {name}")
    return path


def check_usage(row):
    require(isinstance(row, dict), "usage rows must be objects")
    fields(row, "stage source")
    require(row["stage"] in STAGES, "unknown token stage")
    for key in COUNTS:
        val = row.get(key)
        require(val is None or (type(val) is int and val >= 0), f"invalid token count: {key}")
    for detail, total in (("cached_input_tokens", "input_tokens"), ("reasoning_output_tokens", "output_tokens")):
        if row.get(detail) is not None and row.get(total) is not None:
            require(row[detail] <= row[total], f"{detail} exceeds {total}")
    require(row["source"] != "unavailable" or all(row.get(key) is None for key in COUNTS),
            "unavailable usage must use null")


def check_attempt(root, hypothesis_id, folder, claim_ids):
    match = re.fullmatch(ATTEMPT, folder.name)
    require(match is not None, f"invalid run name: {folder.name}")
    date.fromisoformat(match[1])
    plan = record(folder / "plan.json")
    fields(plan, "hypothesis_id run_id origin mode input_provenance command baseline comparator "
                 "independent_unit metric positive_if negative_if validity_checks")
    require((plan["hypothesis_id"], plan["run_id"]) == (hypothesis_id, folder.name), "plan IDs do not match its path")
    require(plan["origin"] in {"prospective", "historical"}, "unknown protocol origin")
    require(plan["mode"] in MODES, "unknown test mode")
    require(plan.get("data_access") in {"public", "synthetic", "local-private", "none"}, "unknown data access")
    require(plan["mode"] not in {"physical", "private-analysis"} or plan["data_access"] == "local-private",
            "physical and private-analysis data must stay local")
    if plan["mode"] in {"physical", "private-analysis"}:
        fields(plan, "approval")
    pending_approval = plan.get("approval") == "pending"
    plan_hash = fingerprint(plan)
    result_path = folder / "result.json"
    if not result_path.exists():
        action = f"Read {folder.relative_to(root).as_posix()}/plan.json and check prerequisites."
        return "planned" if not pending_approval else "awaiting approval", not pending_approval, action

    result = record(result_path)
    fields(result, "outcome decision summary limitations next_action")
    require(result.get("plan_sha256") == plan_hash, "result refers to a different plan")
    require(result["decision"] in DECISIONS.get(result["outcome"], set()), "incompatible outcome and decision")
    require(not pending_approval or result["outcome"] == "blocked", "approval pending for attempted work")
    require(type(result.get("ready")) is bool, "result.ready must be true or false")
    require(result["decision"] not in {"drop", "blocked"} or not result["ready"],
            "dropped or blocked attempts cannot be marked ready")
    report = (folder / "REPORT.md").read_text(encoding="utf-8-sig")
    require(re.findall(r"^## ([^\r\n]+)$", report, re.M) == HEADINGS, "REPORT.md needs the four standard headings in order")
    for heading, body in zip(HEADINGS, re.split(r"^## [^\r\n]+$", report, flags=re.M)[1:]):
        require(body.strip(), f"empty report section: {heading}")
    artifacts = result.get("artifacts")
    require(isinstance(artifacts, list), "artifacts must be a list of shared files")
    for path in artifacts:
        repo_file(root, path)
    claims = result.get("claims")
    require(isinstance(claims, list) and all(isinstance(claim, str) and claim in claim_ids for claim in claims),
            "claims must be verified claim IDs from the ledger")
    metrics = result.get("metrics")
    require(isinstance(metrics, list), "metrics must be a list")
    if result["outcome"] in {"positive", "negative"}:
        require(artifacts or claims, "positive and negative outcomes require a traceable artifact or verified claim")
    for metric in metrics:
        require(isinstance(metric, dict), "metrics must be objects")
        fields(metric, "name unit")
        require(type(metric.get("value")) in (int, float) and math.isfinite(metric["value"]), "metric value must be finite")
    usage = result.get("usage")
    require(isinstance(usage, list) and usage, "record stage usage or an unavailable row")
    for row in usage:
        check_usage(row)
    require(len({row["stage"] for row in usage}) == len(usage), "duplicate usage stage")
    return f"{result['outcome']} / {result['decision']}", result["ready"], result["next_action"]


def topic_ids(root):
    topic_text = (root / "knowledge/MECHANICAL-TOPICS.md").read_text(encoding="utf-8-sig")
    return set(re.findall(r"\*\*(M\d{2})\s", topic_text))


def inspect(root=ROOT):
    topics = topic_ids(root)
    claim_text = (root / "knowledge/CLAIMS.md").read_text(encoding="utf-8-sig")
    claims = set(re.findall(r"^\| (C\d+) \|.*\| VERIFIED-(?:FULLTEXT|ABSTRACT) \|", claim_text, re.M))
    entries = []
    attempts = 0
    folders = sorted(p for p in (root / "experiments").iterdir() if p.is_dir())
    for folder in folders:
        try:
            require(re.fullmatch(SLUG, folder.name) is not None, "invalid hypothesis directory name")
            hypothesis = record(folder / "hypothesis.json")
            fields(hypothesis, "id title topic prediction mechanism baseline next_action")
            require(hypothesis["id"] == folder.name and hypothesis["topic"] in topics, "invalid hypothesis ID or topic")
            repo_file(root, hypothesis["baseline"])
            require(type(hypothesis.get("priority")) is int and hypothesis["priority"] > 0, "priority must be a positive integer")
            require(type(hypothesis.get("ready")) is bool, "hypothesis.ready must be true or false")
            status, ready, action = "queued", hypothesis["ready"], hypothesis["next_action"]
            parts = set()
            for attempt in sorted(p for p in (folder / "runs").glob("*") if p.is_dir()):
                slot = attempt.name[:13]
                require(slot not in parts, "duplicate same-day run sequence")
                parts.add(slot)
                status, ready, action = check_attempt(root, folder.name, attempt, claims)
                attempts += 1
            entries.append((hypothesis["priority"], folder.name, hypothesis["topic"], status, ready, action))
        except (OSError, ValueError) as error:
            raise ValueError(f"experiments/{folder.name}: {error}") from error
    return sorted(entries), attempts


def usage_from_events(lines, stage):
    completed = []
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("type") == "turn.completed":
            completed.append(event.get("usage"))
    require(len(completed) < 2, "stream has multiple completed turns; attribute each separately")
    usage = completed[0] if completed else None
    result = {"stage": stage, "source": "codex-cli-jsonl" if isinstance(usage, dict) else "unavailable"}
    result.update({k: usage.get(k) if isinstance(usage, dict) else None for k in COUNTS})
    check_usage(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="Validate the ledger and completed run records")
    commands.add_parser("status", help="Show current decisions and ready work in priority order")
    commands.add_parser("coverage", help="List registered hypotheses by mechanical topic")
    commands.add_parser("tokens", help="List recorded usage by hypothesis, run and stage")
    planned = commands.add_parser("fingerprint", help="Print a canonical plan hash")
    planned.add_argument("path")
    metering = commands.add_parser("usage", help="Read only completion usage from one Codex JSONL stream on stdin")
    metering.add_argument("--stage", choices=STAGES, required=True)
    args = parser.parse_args()
    try:
        if args.command == "fingerprint":
            path = repo_file(ROOT, args.path)
            require(path.name == "plan.json" and path.is_relative_to(ROOT / "experiments"), "expected an experiment plan.json")
            print(fingerprint(record(path)))
        elif args.command == "usage":
            print(json.dumps(usage_from_events(sys.stdin, args.stage), indent=2))
        else:
            entries, attempts = inspect()
            if args.command == "coverage":
                for topic in sorted(topic_ids(ROOT)):
                    keys = ", ".join(entry[1] for entry in entries if entry[2] == topic)
                    print(f"{topic}: {keys or 'no registered hypothesis'}")
                return
            if args.command == "tokens":
                print("hypothesis | run | stage | source | input | output | cached input | reasoning output")
                for path in sorted((ROOT / "experiments").glob("*/runs/*/result.json")):
                    for row in record(path)["usage"]:
                        counts = [str(row[key]) if row.get(key) is not None else "UNKNOWN" for key in COUNTS]
                        print(" | ".join([path.parent.parent.parent.name, path.parent.name,
                                        row["stage"], row["source"], *counts]))
                return
            print(f"{len(entries)} hypotheses, {attempts} registered attempts")
            if args.command == "status":
                for _, key, topic, status, ready, action in sorted(entries, key=lambda entry: not entry[4]):
                    availability = "READY" if ready else "HOLD"
                    print(f"{availability} {key} ({topic}) - {status}")
                    print(f"  {action}")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Research ledger: {error}\n")


if __name__ == "__main__":
    main()
