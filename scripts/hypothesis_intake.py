"""Build and check desk-research proposals before adding them to the shared ring."""

import json
from pathlib import Path
import re

from research import SLUG, fields, record, repo_file, require, topic_ids, verified_claim_ids


TEXT = ("title", "prediction", "mechanism", "closest_work", "novelty_test", "rival",
        "control", "metric", "falsifier", "resources", "proposal_change", "next_action")
KEYS = {"id", "topic", "priority", "mode", "evidence", "baseline", *TEXT}
DESK = ("analytic", "synthetic", "public-data", "literature")
TEMPLATE = {key: "" for key in TEXT}


def template(topic, title="", slug="", priority=50):
    return {"id": slug, "topic": topic, "priority": priority, "mode": "",
            "baseline": "docs/pilot-protocol.md", "evidence": [], **TEMPLATE, "title": title}


def ideas(root, args):
    """Surface less explored subjects, rival tests and evidence, without asserting novelty."""
    hypotheses = [record(path) for path in sorted((root / "experiments").glob("*/hypothesis.json"))]
    lanes = {}
    for line in (root / "knowledge/MECHANICAL-TOPICS.md").read_text(encoding="utf-8-sig").splitlines():
        match = re.match(r"\| \*\*(M\d\d) · (.+?)\*\* \| (.+?) \| (.+?) \|", line)
        if match:
            topic, name, question, check = match.groups()
            lanes[topic] = (name, question, check)
    require(not args.topic or args.topic in lanes, "unknown topic, see knowledge/MECHANICAL-TOPICS.md")
    require(args.count > 0, "count must be positive")
    groups = {t: [h["id"] for h in hypotheses if h["topic"] == t] for t in lanes}
    topics = [args.topic] if args.topic else sorted(lanes, key=lambda t: (len(groups[t]), t))[:args.count]
    if args.template:
        return [json.dumps([template(t) for t in topics], indent=2)]
    lines = ["Discovery prompts only. Check the closest work and prior attempts before proposing."]
    for topic in topics:
        name, question, check = lanes[topic]
        lines.extend([f"{topic} {name}", f"  Question: {question}", f"  First check: {check}",
                      f"  Existing: {', '.join(groups[topic]) or 'none'}"])
    return lines


def validate(root, proposal):
    require(isinstance(proposal, dict) and set(proposal) == KEYS,
            "use exactly the proposal fields shown by queue ideas --template")
    fields(proposal, "id topic mode baseline " + " ".join(TEXT))
    require(re.fullmatch(SLUG, proposal["id"]), "invalid hypothesis id")
    require(proposal["topic"] in topic_ids(root), "unknown mechanical topic")
    require(proposal["mode"] in DESK, "queue a desk test only, keep private and physical tests on hold")
    require(type(proposal["priority"]) is int and proposal["priority"] > 0, "invalid priority")
    evidence = proposal["evidence"]
    verified = verified_claim_ids(root)
    require(isinstance(evidence, list) and evidence and
            all(isinstance(k, str) and k in verified for k in evidence) and len(set(evidence)) == len(evidence),
            "evidence must list distinct verified claim IDs")
    require(proposal["baseline"].startswith(("docs/", "knowledge/reviews/")), "use a shared baseline")
    repo_file(root, proposal["baseline"])
    for key in TEXT:
        value = proposal[key].strip()
        require(value.casefold() not in {"todo", "unknown", "tbd", "n/a", "..."} and
                not re.search(r"(?i)(?:\b(?:data|books)[/\\]|\b[a-z]:[/\\]|/users/|/home/)", value),
                f"unfinished text or private path in {key}")
    require(proposal["prediction"].casefold().strip() != proposal["falsifier"].casefold().strip(),
            "state a distinct falsifier")


def normal(text):
    return " ".join(re.findall(r"\w+", text.casefold().replace("_", " ")))


def prepare(root, config, path):
    batch = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    require(isinstance(batch, list) and batch, "expected a nonempty JSON array of desk proposals")
    existing = [record(p) for p in (root / "experiments").glob("*/hypothesis.json")]
    known = existing + config["items"]
    titles = {normal(entry["title"]) for entry in known}
    ids = {entry["id"] for entry in existing} | {entry.get("hypothesis_id") for entry in config["items"]}
    for proposal in batch:
        validate(root, proposal)
        slug = proposal["id"]
        title = normal(proposal["title"])
        require(slug not in ids and not (root / "experiments" / slug).exists(),
                f"duplicate hypothesis {slug}, inspect its history")
        require(title and title not in titles, f"duplicate or empty title for {slug}")
        ids.add(slug)
        titles.add(title)
    return [{**proposal, "ready": True} for proposal in batch]


def verify_registration(root, item):
    slug = item.get("hypothesis_id")
    require(slug, "missing hypothesis id on proposal")
    hypothesis = record(repo_file(root, f"experiments/{slug}/hypothesis.json"))
    require(hypothesis.get("ready") is True, f"initial desk registration incomplete: {slug}")
    validate(root, {key: val for key, val in hypothesis.items() if key != "ready"})
    require(hypothesis["id"] == slug and
            all(hypothesis[key] == item[key] for key in ("title", "topic", "priority")),
            f"queue and hypothesis disagree for {slug}")
