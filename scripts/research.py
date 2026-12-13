"""Check and resume the mechanical hypothesis ledger using only the standard library."""

import argparse
from datetime import date
from hashlib import sha256
import json
import math
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import subprocess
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
LEGACY = {
    ("tool-group-split-audit", "2026-12-10-01-vicomtech"),
    ("extradrey-cross-speed-coverage", "2026-12-11-01-coverage"),
    ("extradrey-exposure-baseline", "2026-12-11-01-time-only"),
}
RESOURCE_FIELDS = "software access compute implementation"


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


def shared_path(name):
    require(isinstance(name, str) and name and "\\" not in name, "use repository-relative paths with /")
    relative = PurePosixPath(name)
    require(relative.parts and not relative.is_absolute() and not PureWindowsPath(name).drive
            and ".." not in relative.parts, f"path escapes the repository: {name}")
    require(relative.parts[0].casefold() not in {"data", "books", ".git"}
            or relative.as_posix() == "books/README.md", f"private path in shared record: {name}")
    return relative


def repo_file(root, name):
    path = (root / shared_path(name)).resolve()
    require(path.is_relative_to(root) and path.is_file(), f"missing or external file: {name}")
    shared_path(path.relative_to(root).as_posix())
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


def mapping(value, key):
    part = value.get(key)
    require(isinstance(part, dict), f"{key} must be an object")
    return part


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                          encoding="utf-8", errors="replace", check=False)


def ancestor(root, earlier, later="HEAD"):
    require(isinstance(earlier, str) and re.fullmatch(r"[a-f0-9]{40}", earlier), "expected a full Git commit SHA")
    require(git(root, "merge-base", "--is-ancestor", earlier, later).returncode == 0,
            f"{earlier} is not an ancestor of {later}; check Git history depth")


def snapshot(root, commit, path):
    name = path.relative_to(root).as_posix()
    return git(root, "show", f"{commit}:{name}")


def committed_file(root, commit, name):
    entry = git(root, "--literal-pathspecs", "ls-tree", "--full-tree", commit, "--", name)
    metadata = entry.stdout.partition("\t")[0].split()
    require(entry.returncode == 0 and metadata, f"{name} missing from {commit}")
    require(metadata[1] == "blob" and metadata[0] != "120000", f"{name} is not a regular file at {commit}")
    return metadata[0], metadata[2]


def match_snapshot(root, commit, path, expected):
    saved = snapshot(root, commit, path)
    require(saved.returncode == 0, f"{path.name} missing from {commit}")
    if path.suffix == ".json":
        same = fingerprint(json.loads(saved.stdout.lstrip("\ufeff"))) == fingerprint(expected)
    else:
        same = saved.stdout == expected
    require(same, f"{path.name} differs from the reviewed snapshot")


def check_proposal(plan, claim_ids):
    fields(plan, "proposed_by method_basis")
    fields(mapping(plan, "resources"), RESOURCE_FIELDS)
    refs = plan.get("literature")
    require(isinstance(refs, list) and all(isinstance(ref, str) and ref in claim_ids for ref in refs),
            "literature must list verified claim IDs; explain an empty list in method_basis")
    if "execution_snapshot" in plan:
        execution = mapping(plan, "execution_snapshot")
        fields(execution, "commit")
        paths = execution.get("paths")
        require(isinstance(paths, list) and paths and all(isinstance(path, str) for path in paths),
                "execution_snapshot.paths must list shared execution files")
    rule = mapping(plan, "criterion")
    require(rule.get("type") in {"numeric", "rubric"}, "criterion.type must be numeric or rubric")
    if rule["type"] == "numeric":
        fields(rule, "metric unit direction")
        require(rule["direction"] in {"higher", "lower"}, "criterion direction must be higher or lower")
        require(finite(rule.get("positive")) and finite(rule.get("negative")), "criteria need finite thresholds")
        if rule["direction"] == "higher":
            require(rule["positive"] > rule["negative"], "thresholds must leave an inconclusive range")
        else:
            require(rule["positive"] < rule["negative"], "thresholds must leave an inconclusive range")


def check_review(root, review, authors, checks, statuses):
    fields(review, "reviewer mode status method")
    require(review["reviewer"].strip().casefold() not in {name.strip().casefold() for name in authors},
            "the proposal author or experiment executor cannot self-review")
    require(review["mode"] in {"manual", "independent-loop"}, "unknown review mode")
    require(review["status"] in statuses, "unknown review status")
    fields(mapping(review, "checks"), checks)
    require(isinstance(review.get("evidence"), list) and review["evidence"],
            "review evidence must identify at least one shared file")
    for path in review["evidence"]:
        repo_file(root, path)


def check_design_review(root, folder, plan):
    review = record(folder / "design-review.json")
    check_review(root, review, [plan["proposed_by"]], "problem method criteria resources", {"approved", "revise"})
    require(review.get("plan_sha256") == fingerprint(plan), "design review refers to a different plan")
    return review


def check_design_commit(root, folder, plan, review, commit):
    ancestor(root, commit)
    require(review["status"] == "approved" and plan.get("approval") != "pending",
            "the design or local access approval is pending")
    match_snapshot(root, commit, folder / "plan.json", plan)
    match_snapshot(root, commit, folder / "design-review.json", review)
    for name in ("result.json", "result-review.json", "REPORT.md"):
        require(snapshot(root, commit, folder / name).returncode != 0, "the design commit already contains results")


def check_execution_snapshot(root, plan, design_commit):
    execution = plan.get("execution_snapshot")
    if execution is None:
        return
    revision = execution["commit"]
    ancestor(root, revision, design_commit)
    for name in execution["paths"]:
        require(shared_path(name).as_posix() == name, f"execution file needs its canonical Git path: {name}")
        require(committed_file(root, revision, name) == committed_file(root, design_commit, name),
                f"execution file differs from the pinned revision: {name}")


def check_interval(plan, result, review):
    rule = plan["criterion"]
    if rule["type"] != "numeric" or result["outcome"] not in {"positive", "negative"}:
        return
    matches = [m["value"] for m in result["metrics"] if (m["name"], m["unit"]) == (rule["metric"], rule["unit"])]
    require(len(matches) == 1, "conclusive review needs exactly one result for the frozen metric and unit")
    interval = mapping(review, "interval")
    fields(interval, "basis")
    low, high = interval.get("lower"), interval.get("upper")
    require(finite(low) and finite(high) and low <= matches[0] <= high, "review interval must contain the observed metric")
    boundary = rule[result["outcome"]]
    needs_higher = (rule["direction"] == "higher") == (result["outcome"] == "positive")
    require(low >= boundary if needs_higher else high <= boundary,
            "the validated interval does not clear the frozen threshold")


def check_result_review(root, folder, plan, result, report):
    review_path = folder / "result-review.json"
    review = record(review_path)
    check_review(root, review, [plan["proposed_by"], result["executor"]],
                 "provenance reproduction criteria limitations", {"approved", "revise", "inconclusive"})
    fields(review, "conclusion next_action")
    require(review["conclusion"] in DECISIONS, "unknown reviewed conclusion")
    require(review.get("result_sha256") == fingerprint(result), "result review refers to a different result")
    commit = review.get("result_commit")
    ancestor(root, commit)
    ancestor(root, result["design_commit"], commit)
    match_snapshot(root, commit, folder / "result.json", result)
    match_snapshot(root, commit, folder / "REPORT.md", report)
    require(snapshot(root, commit, review_path).returncode != 0, "the result commit already contains a result review")
    for name in result["artifacts"]:
        committed_file(root, commit, repo_file(root, name).relative_to(root).as_posix())
    if review["status"] == "approved":
        require(review["conclusion"] == result["outcome"], "approval must agree with the registered outcome")
        check_interval(plan, result, review)
    if review["status"] == "inconclusive":
        require(review["conclusion"] == "inconclusive", "inconclusive review must report an inconclusive conclusion")
    committed = snapshot(root, "HEAD", review_path)
    if committed.returncode != 0 or fingerprint(json.loads(committed.stdout.lstrip("\ufeff"))) != fingerprint(review):
        return "result review awaiting commit", False, "Commit the result review and its evidence."
    if review["status"] == "approved":
        return f"{result['outcome']} / {result['decision']} (reviewed)", result["ready"], review["next_action"]
    return f"result review: {review['status']}", False, review["next_action"]


def check_attempt(root, hypothesis_id, folder, claim_ids, *, head=None):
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
    result_review_path = folder / "result-review.json"
    historical = plan["origin"] == "historical"
    if historical:
        require((hypothesis_id, folder.name) in LEGACY, "historical review exemption is limited to migrated attempts")
    else:
        check_proposal(plan, claim_ids)
        if not (folder / "design-review.json").exists():
            require(not result_path.exists() and not result_review_path.exists(), "result recorded without a design review")
            return "awaiting design review", False, "Request independent review of the frozen plan."
        review = check_design_review(root, folder, plan)
        if review["status"] == "revise":
            require(not result_path.exists() and not result_review_path.exists(), "results require an approved design")
            return "design needs revision", False, "Resolve the design review in a new attempt."
    if not result_path.exists():
        require(not result_review_path.exists(), "result review recorded without its result")
        require(not (folder / "REPORT.md").exists(), "report recorded without its result")
        if not historical and not pending_approval:
            head = head or git(root, "rev-parse", "HEAD").stdout.strip()
            try:
                check_design_commit(root, folder, plan, review, head)
            except ValueError:
                return "approved design awaiting commit", False, "Commit the plan and approval, then run preflight."
            try:
                check_execution_snapshot(root, plan, head)
            except ValueError as error:
                return "execution snapshot on hold", False, str(error)
        action = f"Read {folder.relative_to(root).as_posix()}/plan.json and check prerequisites."
        return "planned" if not pending_approval else "awaiting approval", not pending_approval, action

    result = record(result_path)
    if not historical:
        fields(result, "executor design_commit")
        fields(mapping(result, "resources_used"), RESOURCE_FIELDS)
        check_design_commit(root, folder, plan, review, result["design_commit"])
        check_execution_snapshot(root, plan, result["design_commit"])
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
        require(finite(metric.get("value")), "metric value must be finite")
    usage = result.get("usage")
    require(isinstance(usage, list) and usage, "record stage usage or an unavailable row")
    for row in usage:
        check_usage(row)
    require(len({row["stage"] for row in usage}) == len(usage), "duplicate usage stage")
    if historical:
        return f"{result['outcome']} / {result['decision']} (historical)", result["ready"], result["next_action"]
    if not result_review_path.exists():
        return "awaiting result review", False, "Commit the provisional result and report, then request independent review."
    return check_result_review(root, folder, plan, result, report)


def topic_ids(root):
    topic_text = (root / "knowledge/MECHANICAL-TOPICS.md").read_text(encoding="utf-8-sig")
    return set(re.findall(r"\*\*(M\d{2})\s", topic_text))


def verified_claim_ids(root):
    claim_text = (root / "knowledge/CLAIMS.md").read_text(encoding="utf-8-sig")
    return set(re.findall(r"^\| (C\d+) \|.*\| VERIFIED-(?:FULLTEXT|ABSTRACT) \|", claim_text, re.M))


def inspect(root=ROOT):
    topics = topic_ids(root)
    claims = verified_claim_ids(root)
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
    progress = commands.add_parser("progress", help="Refresh PROGRESS.md and the README graphic")
    progress.add_argument("--check", action="store_true", help="Fail on stale progress files without writing")
    commands.add_parser("tokens", help="List recorded usage by hypothesis, run and stage")
    planned = commands.add_parser("fingerprint", help="Print a canonical plan or result hash")
    planned.add_argument("path")
    flight = commands.add_parser("preflight", help="Verify an approved, committed design before running an attempt")
    flight.add_argument("path")
    metering = commands.add_parser("usage", help="Read only completion usage from one Codex JSONL stream on stdin")
    metering.add_argument("--stage", choices=STAGES, required=True)
    import research_queue
    research_queue.add_parser(commands)
    args = parser.parse_args()
    try:
        if args.command == "queue":
            research_queue.run(args)
        elif args.command == "progress":
            from research_progress import refresh
            paths = refresh(ROOT, check=args.check)
            print("Progress up to date: " + ", ".join(paths))
        elif args.command == "fingerprint":
            path = repo_file(ROOT, args.path)
            require(path.name in {"plan.json", "result.json"} and path.is_relative_to(ROOT / "experiments"),
                    "expected an experiment plan.json or result.json")
            print(fingerprint(record(path)))
        elif args.command == "preflight":
            path = repo_file(ROOT, args.path)
            relative = path.relative_to(ROOT).parts
            require(len(relative) == 5 and relative[0] == "experiments" and relative[2] == "runs"
                    and path.name == "plan.json", "expected an experiment plan.json")
            plan = record(path)
            require(plan.get("origin") == "prospective" and not (path.parent / "result.json").exists(),
                    "preflight is for a prospective attempt before results")
            head = git(ROOT, "rev-parse", "HEAD").stdout.strip()
            state, ready, action = check_attempt(ROOT, relative[1], path.parent, verified_claim_ids(ROOT), head=head)
            require(ready, f"{state}: {action}")
            execution = plan.get("execution_snapshot")
            if execution is not None:
                paths = execution["paths"]
                diff = git(ROOT, "--literal-pathspecs", "diff", "--no-ext-diff", "--quiet", head, "--", *paths)
                require(diff.returncode == 0, "execution files differ from the approved design checkout")
            print(head)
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
                ring = {}
                if (ROOT / "queue/QUEUE.json").is_file():
                    ring = {x["hypothesis_id"]: x for x in research_queue.load_config(ROOT)["items"]
                            if x.get("hypothesis_id") and x["state"] != "done"}
                for _, key, topic, status, ready, action in sorted(entries, key=lambda entry: not entry[4]):
                    availability = "READY" if ready else "HOLD"
                    if key in ring:
                        item = ring[key]
                        availability = f"{item['state'].upper()} {item['id']}"
                        if item["state"] == "queued":
                            action = "Claim via queue claim before starting. " + action
                        elif item["state"] == "claimed":
                            action = "Reserved. Check queue list for the owner and lease."
                        else:
                            action = "Inspect queue dlq before requeuing."
                    print(f"{availability} {key} ({topic}) - {status}")
                    print(f"  {action}")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Research ledger: {error}\n")


if __name__ == "__main__":
    main()
