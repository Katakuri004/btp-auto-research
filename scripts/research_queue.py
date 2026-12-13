"""Circular hypothesis queue with Git-atomic locks, leases and a dead-letter path.

The lock is the push. Two agents cannot both fast-forward the same ref from one
parent commit, so a successful push to the shared branch *is* the mutual exclusion.
A rejected push means another agent won the race; retry the operation from a fresh clone.
"""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import sys

import hypothesis_intake as intake
from queue_git import checked, online, publish
from research import ROOT, SLUG, check_attempt, fingerprint, record, require, shared_path, verified_claim_ids

QUEUE_DIR = "queue"
CONFIG_NAME = "QUEUE.json"
DISPATCH_MODES = ("ring", "window", "strict", "priority")
ITEM_STATES = ("queued", "claimed", "done", "dead")
LOCK_STATES = ("claimed", "designed", "executed", "reviewed")
RELEASE_REASONS = ("blocked", "abandon", "superseded", "expired", "invalid")
SCHEMA_VERSION = 1
DEFAULT_LEASE_SECONDS = 14400
DEFAULT_MAX_ATTEMPTS = 3
DEFAULT_WINDOW = 3
AGENT_ID = r"[a-z0-9]+(?:[-.][a-z0-9]+)*"
QUEUE_ID = r"q-\d{4,}"


def now():
    return datetime.now(timezone.utc).replace(microsecond=0)


def stamp(moment_value):
    return moment_value.strftime("%Y-%m-%dT%H:%M:%SZ")


def moment(text, label):
    require(isinstance(text, str) and text.strip(), f"missing timestamp: {label}")
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(f"invalid timestamp in {label}: {text}") from error
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def queue_root(root):
    return root / QUEUE_DIR


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


def default_config():
    return {
        "schema_version": SCHEMA_VERSION,
        "dispatch_mode": "ring",
        "max_in_flight": DEFAULT_WINDOW,
        "lease_seconds": DEFAULT_LEASE_SECONDS,
        "max_attempts": DEFAULT_MAX_ATTEMPTS,
        "cursor": 0,
        "items": [],
    }


def check_item(item):
    require(isinstance(item, dict), "queue items must be objects")
    require(isinstance(item.get("id"), str) and re.fullmatch(QUEUE_ID, item["id"]), "queue id must look like q-0001")
    for key in ("title", "topic", "created_at", "created_by"):
        require(isinstance(item.get(key), str) and item[key].strip(), f"queue item {item.get('id')} missing {key}")
    require(item.get("state") in ITEM_STATES, f"queue item {item['id']} has an unknown state")
    require(type(item.get("priority")) is int and item["priority"] > 0, "priority must be a positive integer")
    require(type(item.get("attempts")) is int and item["attempts"] >= 0, "attempts must be a non-negative integer")
    hypothesis = item.get("hypothesis_id")
    require(hypothesis is None or (isinstance(hypothesis, str) and re.fullmatch(SLUG, hypothesis)),
            f"queue item {item['id']} has an invalid hypothesis_id")
    moment(item["created_at"], f"{item['id']}.created_at")


def check_config(config):
    require(config.get("schema_version") == SCHEMA_VERSION, "unsupported queue schema_version")
    require(config.get("dispatch_mode") in DISPATCH_MODES, f"dispatch_mode must be one of {DISPATCH_MODES}")
    for key, low in (("max_in_flight", 1), ("lease_seconds", 60), ("max_attempts", 1), ("cursor", 0)):
        value = config.get(key)
        require(type(value) is int and value >= low, f"{key} must be an integer >= {low}")
    items = config.get("items")
    require(isinstance(items, list), "items must be a list")
    seen = set()
    active = set()
    for item in items:
        check_item(item)
        require(item["id"] not in seen, f"duplicate queue id: {item['id']}")
        seen.add(item["id"])
        key = item.get("hypothesis_id")
        if key and item["state"] in ("queued", "claimed"):
            require(key not in active, f"duplicate active hypothesis {key}")
            active.add(key)
        if item["state"] == "queued":
            require(item["attempts"] < config["max_attempts"], "exhausted item must enter dead-letter")
    require(config["cursor"] < max(len(items), 1), "cursor is outside the ring")


def load_config(root):
    path = queue_root(root) / CONFIG_NAME
    require(path.is_file(), f"missing {QUEUE_DIR}/{CONFIG_NAME}; run: research.py queue init")
    config = record(path)
    check_config(config)
    return config


def save_config(root, config):
    check_config(config)
    write_json(queue_root(root) / CONFIG_NAME, config)


def next_queue_id(items):
    used = [int(item["id"].split("-")[1]) for item in items]
    return f"q-{max(used, default=0) + 1:04d}"


def find_item(config, queue_id):
    for index, item in enumerate(config["items"]):
        if item["id"] == queue_id:
            return index, item
    raise ValueError(f"unknown queue id: {queue_id}")


def lock_path(root, queue_id):
    return queue_root(root) / "locks" / f"{queue_id}.json"


def dead_path(root, queue_id):
    return queue_root(root) / "dead-letter" / f"{queue_id}.json"


def check_lock(lock):
    require(isinstance(lock.get("queue_id"), str) and re.fullmatch(QUEUE_ID, lock["queue_id"]), "invalid lock queue_id")
    require(isinstance(lock.get("agent_id"), str) and re.fullmatch(AGENT_ID, lock["agent_id"]), "invalid lock agent_id")
    require(lock.get("state") in LOCK_STATES, "unknown lock state")
    require(type(lock.get("attempt")) is int and lock["attempt"] >= 1, "lock attempt must be >= 1")
    require(type(lock.get("lease_seconds")) is int and lock["lease_seconds"] >= 60, "invalid lease_seconds")
    for key in ("claimed_at", "heartbeat_at", "expires_at"):
        moment(lock.get(key), f"lock.{key}")
    run_path = lock.get("run_path")
    require(run_path is None or isinstance(run_path, str), "run_path must be a string or null")
    if isinstance(run_path, str):
        shared_path(run_path)


def load_locks(root):
    folder = queue_root(root) / "locks"
    locks = {}
    if not folder.is_dir():
        return locks
    for path in sorted(folder.glob("*.json")):
        lock = record(path)
        check_lock(lock)
        require(lock["queue_id"] == path.stem, f"lock file name does not match queue_id: {path.name}")
        locks[lock["queue_id"]] = lock
    return locks


def expired(lock, reference=None):
    return moment(lock["expires_at"], "lock.expires_at") <= (reference or now())


def live_locks(locks, reference=None):
    return {key: lock for key, lock in locks.items() if not expired(lock, reference)}


def audit(root, agent_id, action, detail):
    event = {"at": stamp(now()), "agent_id": agent_id, "action": action, **detail}
    unique = fingerprint(event)[:8]
    name = f"{now().strftime('%Y%m%dT%H%M%SZ')}-{agent_id}-{action}-{unique}.json"
    write_json(queue_root(root) / "audit" / name, event)
    return event


def select(config, locks, reference=None):
    """Return the index of the next claimable item, or None. Pure: no I/O."""
    items = config["items"]
    if not items:
        return None
    held = live_locks(locks, reference)
    mode = config["dispatch_mode"]
    free = [i for i, item in enumerate(items) if item["state"] == "queued" and item["id"] not in held]
    if not free:
        return None
    if mode == "window" and len(held) >= config["max_in_flight"]:
        return None
    if mode == "priority":
        return min(free, key=lambda i: (items[i]["priority"], i))
    cursor = config["cursor"] % len(items)
    return sorted(free, key=lambda i: ((i - cursor) % len(items), i))[0]


def blocking_predecessors(config, index):
    """Items that must be DONE before items[index] may complete under strict mode."""
    return [item["id"] for item in config["items"][:index] if item["state"] not in ("done", "dead")]


def reap(root, config, locks, *, reference=None):
    """Expire stale leases back to the ring or the dead-letter queue."""
    reference = reference or now()
    events = []
    for queue_id, lock in sorted(locks.items()):
        if not expired(lock, reference):
            continue
        _, item = find_item(config, queue_id)
        if item["attempts"] >= config["max_attempts"]:
            item["state"] = "dead"
            write_json(dead_path(root, queue_id), {
                "queue_id": queue_id,
                "hypothesis_id": item.get("hypothesis_id"),
                "reason": "lease expired after the maximum number of attempts",
                "attempts": item["attempts"],
                "last_agent": lock["agent_id"],
                "last_state": lock["state"],
                "expired_at": lock["expires_at"],
                "recorded_at": stamp(reference),
                "needs_human": True,
            })
            action = "dead-letter"
        else:
            item["state"] = "queued"
            action = "reap"
        lock_path(root, queue_id).unlink(missing_ok=True)
        events.append(audit(root, lock["agent_id"], action,
                            {"queue_id": queue_id, "attempt": lock["attempt"], "reason": "expired"}))
        del locks[queue_id]
    return events


def op_init(root, args):
    path = queue_root(root) / CONFIG_NAME
    require(not path.is_file(), "the queue already exists")
    config = default_config()
    config["dispatch_mode"] = args.dispatch_mode
    save_config(root, config)
    for folder in ("locks", "dead-letter", "audit"):
        (queue_root(root) / folder).mkdir(parents=True, exist_ok=True)
        (queue_root(root) / folder / ".gitkeep").write_text("", encoding="utf-8")
    return [f"initialised {QUEUE_DIR}/ in {args.dispatch_mode} mode"]


def op_generate(root, args):
    if not args.from_file:
        require(args.title and args.topic, "supply --from-file or a draft --title and --topic")
        require(not args.publish and not args.offline, "a title alone cannot enter the live queue")
        return [json.dumps([intake.template(args.topic, args.title, args.hypothesis_id or "", args.priority)],
                           indent=2)]
    require(not (args.title or args.topic or args.hypothesis_id), "set all proposal fields inside the batch")
    config = load_config(root)
    batch = intake.prepare(root, config, args.from_file)
    if not (args.publish or args.offline):
        return [f"Preview only: {len(batch)} validated proposal(s), no files changed"] + [
            f"  {p['topic']} {p['id']} - {p['title']}" for p in batch]
    paths, messages = [], []
    for hypothesis in batch:
        slug = hypothesis["id"]
        queue_id = next_queue_id(config["items"])
        item = {key: hypothesis[key] for key in ("title", "topic", "priority")}
        item.update(id=queue_id, state="queued", attempts=0, created_by=args.agent, created_at=stamp(now()),
                    hypothesis_id=slug, proposal_version=1)
        config["items"].append(item)
        paths.append(f"experiments/{slug}/hypothesis.json")
        write_json(root / paths[-1], hypothesis)
        audit(root, args.agent, "generate", {"queue_id": queue_id, "hypothesis_id": slug, "title": item["title"]})
        messages.append(f"queued {queue_id}: {slug}")
    save_config(root, config)
    verify(root)
    publish(root, args.branch, f"queue: register {len(batch)} proposals from {args.agent}",
            offline=args.offline, registrations=paths)
    return messages


def op_claim(root, args):
    config = load_config(root)
    locks = load_locks(root)
    events = reap(root, config, locks)
    index = select(config, locks)
    if index is None:
        if events:
            save_config(root, config)
            publish(root, args.branch, "queue: reap expired leases", offline=args.offline)
        return ["no claimable item: ring exhausted, window full or everything in flight"]
    item = config["items"][index]
    require(item.get("proposal_version") == 1, "register the full proposal before claiming")
    intake.verify_registration(root, item)
    started = now()
    lease = config["lease_seconds"]
    lock = {
        "queue_id": item["id"],
        "agent_id": args.agent,
        "state": "claimed",
        "attempt": item["attempts"] + 1,
        "claimed_at": stamp(started),
        "heartbeat_at": stamp(started),
        "expires_at": stamp(started + timedelta(seconds=lease)),
        "lease_seconds": lease,
        "run_path": None,
        "hypothesis_id": item.get("hypothesis_id"),
    }
    check_lock(lock)
    item["state"] = "claimed"
    item["attempts"] += 1
    if config["dispatch_mode"] in ("ring", "window"):
        config["cursor"] = (index + 1) % len(config["items"])
    write_json(lock_path(root, item["id"]), lock)
    save_config(root, config)
    audit(root, args.agent, "claim", {"queue_id": item["id"], "attempt": lock["attempt"],
                                      "dispatch_mode": config["dispatch_mode"]})
    publish(root, args.branch, f"queue: lock {item['id']} for {args.agent}", offline=args.offline)
    label = "OFFLINE ONLY" if args.offline else "LOCK HELD"
    return [f"{label} {item['id']} by {args.agent}",
            f"  title: {item['title']}",
            f"  lease expires {lock['expires_at']} (attempt {lock['attempt']})",
            f"  hypothesis: {item.get('hypothesis_id') or 'not yet registered'}"]


def held_lock(root, queue_id, agent, *, force=False):
    require(re.fullmatch(QUEUE_ID, queue_id), "invalid queue id")
    path = lock_path(root, queue_id)
    require(path.is_file(), f"no lock held on {queue_id}")
    lock = record(path)
    check_lock(lock)
    require(lock["queue_id"] == queue_id, "lock id mismatch")
    require(not expired(lock), "lease expired, run queue reap before continuing")
    require(force or lock["agent_id"] == agent,
            f"{queue_id} is locked by {lock['agent_id']}; use --force to override and record it")
    return lock


def op_heartbeat(root, args):
    lock = held_lock(root, args.queue_id, args.agent)
    beat = now()
    lock["heartbeat_at"] = stamp(beat)
    lock["expires_at"] = stamp(beat + timedelta(seconds=lock["lease_seconds"]))
    if args.state:
        require(LOCK_STATES.index(args.state) >= LOCK_STATES.index(lock["state"]), "lock state cannot regress")
        lock["state"] = args.state
    if args.run_path:
        parts = shared_path(args.run_path).parts
        require(len(parts) == 4 and parts[0] == "experiments" and parts[2] == "runs" and
                (lock.get("hypothesis_id") is None or parts[1] == lock["hypothesis_id"]),
                "run path must belong to the locked hypothesis")
        lock["run_path"] = args.run_path
    check_lock(lock)
    write_json(lock_path(root, args.queue_id), lock)
    audit(root, args.agent, "heartbeat", {"queue_id": args.queue_id, "state": lock["state"]})
    publish(root, args.branch, f"queue: heartbeat {args.queue_id}", offline=args.offline)
    return [f"lease extended to {lock['expires_at']} (state {lock['state']})"]


def op_release(root, args):
    config = load_config(root)
    lock = held_lock(root, args.queue_id, args.agent, force=args.force)
    _, item = find_item(config, args.queue_id)
    if args.reason == "blocked":
        require(args.note.strip(), "describe the blocker and what would resolve it")
    if item["attempts"] >= config["max_attempts"]:
        item["state"] = "dead"
        write_json(dead_path(root, args.queue_id), {
            "queue_id": args.queue_id,
            "hypothesis_id": item.get("hypothesis_id"),
            "reason": args.note or args.reason,
            "attempts": item["attempts"],
            "last_agent": lock["agent_id"],
            "last_state": lock["state"],
            "expired_at": None,
            "recorded_at": stamp(now()),
            "needs_human": True,
        })
        outcome = f"{args.queue_id} moved to the dead-letter queue"
    else:
        item["state"] = "queued"
        outcome = f"{args.queue_id} returned to the ring"
    lock_path(root, args.queue_id).unlink(missing_ok=True)
    save_config(root, config)
    audit(root, args.agent, "release", {"queue_id": args.queue_id, "reason": args.reason, "note": args.note,
                                       "previous_owner": lock["agent_id"], "forced": args.force})
    publish(root, args.branch, f"queue: release {args.queue_id} ({args.reason})", offline=args.offline)
    return [outcome]


def completion_evidence(root, item, lock):
    """A queue item may only finish on a committed, independently reviewed attempt."""
    run_path = lock.get("run_path")
    require(isinstance(run_path, str) and run_path, "set --run-path on the lock before completing")
    folder = (root / shared_path(run_path)).resolve()
    require(folder.is_relative_to(root / "experiments") and folder.is_dir(), f"not an experiment run folder: {run_path}")
    hypothesis = item.get("hypothesis_id")
    require(hypothesis is None or folder.parent.parent.name == hypothesis,
            f"run path does not belong to {hypothesis}")
    for name in ("plan.json", "design-review.json", "result.json", "REPORT.md", "result-review.json"):
        require((folder / name).is_file(), f"cannot complete: {run_path}/{name} is missing")
    review = record(folder / "result-review.json")
    require(review.get("status") in {"approved", "inconclusive"},
            "the independent result review must be approved or inconclusive before completing")
    result = record(folder / "result.json")
    require(review.get("result_sha256") == fingerprint(result), "result review refers to a different result")
    require(folder.parent.name == "runs" and folder.parent.parent.parent == root / "experiments",
            "unexpected experiment run layout")
    require(record(folder / "plan.json").get("origin") == "prospective", "expected a prospective run")
    state, _, _ = check_attempt(root, folder.parent.parent.name, folder, verified_claim_ids(root))
    require(state.endswith("(reviewed)") or state == "result review: inconclusive",
            f"completion requires committed independent evidence: {state}")
    if review["status"] == "inconclusive":
        return {"outcome": "inconclusive", "decision": "retest"}, review
    return result, review


def op_complete(root, args):
    config = load_config(root)
    lock = held_lock(root, args.queue_id, args.agent)
    index, item = find_item(config, args.queue_id)
    result, review = completion_evidence(root, item, lock)
    require(not any(x.get("run_path") == lock["run_path"] for x in config["items"]),
            "this run already completed another item")
    if config["dispatch_mode"] == "strict":
        pending = blocking_predecessors(config, index)
        require(not pending, f"strict mode: finish {', '.join(pending)} before completing {args.queue_id}")
    item["state"] = "done"
    item["outcome"] = result["outcome"]
    item["decision"] = result["decision"]
    item["run_path"] = lock["run_path"]
    item["claimed_at"] = lock["claimed_at"]
    item["completed_at"] = stamp(now())
    item["completed_by"] = args.agent
    lock_path(root, args.queue_id).unlink(missing_ok=True)
    save_config(root, config)
    audit(root, args.agent, "complete", {"queue_id": args.queue_id, "run_path": lock["run_path"],
                                         "outcome": result["outcome"], "review_status": review["status"]})
    publish(root, args.branch, f"queue: complete {args.queue_id} ({result['outcome']})", offline=args.offline)
    return [f"{args.queue_id} done: {result['outcome']} / {result['decision']}"]


def op_reap(root, args):
    config = load_config(root)
    locks = load_locks(root)
    events = reap(root, config, locks)
    if not events:
        return ["no expired leases"]
    save_config(root, config)
    publish(root, args.branch, f"queue: reap {len(events)} expired lease(s)", offline=args.offline)
    return [f"{event['action']} {event['queue_id']} (was {event['agent_id']})" for event in events]


def op_requeue(root, args):
    config = load_config(root)
    path = dead_path(root, args.queue_id)
    require(path.is_file(), f"{args.queue_id} is not in the dead-letter queue")
    _, item = find_item(config, args.queue_id)
    item["state"] = "queued"
    item["attempts"] = 0
    path.unlink()
    save_config(root, config)
    audit(root, args.agent, "requeue", {"queue_id": args.queue_id, "note": args.note})
    publish(root, args.branch, f"queue: requeue {args.queue_id}", offline=args.offline)
    return [f"{args.queue_id} returned to the ring with the attempt counter reset"]


def op_list(root, args):
    config = load_config(root)
    locks = load_locks(root)
    reference = now()
    lines = [f"dispatch_mode={config['dispatch_mode']} cursor={config['cursor']} "
             f"lease={config['lease_seconds']}s max_attempts={config['max_attempts']} "
             f"in_flight={len(live_locks(locks, reference))}/{config['max_in_flight']}"]
    for index, item in enumerate(config["items"]):
        lock = locks.get(item["id"])
        mark = ">" if index == config["cursor"] % max(len(config["items"]), 1) else " "
        detail = f"[{item['state']}]"
        if lock:
            stale = "EXPIRED" if expired(lock, reference) else f"until {lock['expires_at']}"
            detail += f" locked by {lock['agent_id']} ({lock['state']}, {stale})"
        if item.get("outcome"):
            detail += f" -> {item['outcome']}/{item['decision']}"
        lines.append(f"{mark} {item['id']} P{item['priority']} {item['topic']} {detail}")
        lines.append(f"    {item['title']}")
    dead = sorted((queue_root(root) / "dead-letter").glob("*.json")) if (queue_root(root) / "dead-letter").is_dir() else []
    lines.append(f"dead-letter: {len(dead)} item(s)")
    return lines


def op_next(root, args):
    config = load_config(root)
    locks = load_locks(root)
    index = select(config, locks)
    if index is None:
        return ["no claimable item"]
    item = config["items"][index]
    return [f"{item['id']} P{item['priority']} {item['topic']} - {item['title']}"]


def op_dlq(root, args):
    folder = queue_root(root) / "dead-letter"
    entries = sorted(folder.glob("*.json")) if folder.is_dir() else []
    if not entries:
        return ["dead-letter queue is empty"]
    lines = []
    for path in entries:
        entry = record(path)
        lines.append(f"{entry['queue_id']} attempts={entry['attempts']} last={entry.get('last_agent')}")
        lines.append(f"    {entry['reason']}")
    return lines


def verify(root):
    """Invariants that must hold on the shared branch. Raises ValueError on violation."""
    config = load_config(root)
    locks = load_locks(root)
    items = {item["id"]: item for item in config["items"]}
    reference = now()
    for queue_id, lock in locks.items():
        require(queue_id in items, f"lock without a queue item: {queue_id}")
        item = items[queue_id]
        require(item["state"] == "claimed", f"{queue_id} is locked but its state is {item['state']}")
        require(not expired(lock, reference), f"stale lock on the shared branch: {queue_id}; run queue reap")
        require(lock["attempt"] <= config["max_attempts"], f"{queue_id} exceeded max_attempts")
    completed = set()
    for queue_id, item in items.items():
        require(item.get("proposal_version") == 1, "missing or unsupported proposal version")
        intake.verify_registration(root, item)
        if item["state"] == "claimed":
            require(queue_id in locks, f"{queue_id} is marked claimed but holds no lock file")
            require(locks[queue_id]["attempt"] == item["attempts"] and
                    locks[queue_id].get("hypothesis_id") == item.get("hypothesis_id"),
                    f"{queue_id} lock and queue disagree")
        if item["state"] == "done":
            require(queue_id not in locks, f"completed item still locked: {queue_id}")
            require(isinstance(item.get("run_path"), str), f"completed item without a run_path: {queue_id}")
            result, _ = completion_evidence(root, item, item)
            require(item["run_path"] not in completed, "reused completion evidence")
            completed.add(item["run_path"])
            require(all(item.get(k) == result[k] for k in ("outcome", "decision")), "completion mismatch")
        if item["state"] == "dead":
            require(dead_path(root, queue_id).is_file(), f"dead item without a dead-letter record: {queue_id}")
    folder = queue_root(root) / "dead-letter"
    for path in (sorted(folder.glob("*.json")) if folder.is_dir() else []):
        entry = record(path)
        require(entry.get("queue_id") == path.stem, f"dead-letter name mismatch: {path.name}")
        require(isinstance(entry.get("reason"), str) and entry["reason"].strip(), f"dead-letter without a reason: {path.name}")
        require(items.get(path.stem, {}).get("state") == "dead", f"dead-letter entry not marked dead: {path.stem}")
    return config, locks


def op_verify(root, args):
    config, locks = verify(root)
    return [f"queue OK: {len(config['items'])} item(s), {len(live_locks(locks))} live lock(s), "
            f"mode {config['dispatch_mode']}"]


OPERATIONS = {
    "ideas": intake.ideas, "init": op_init, "generate": op_generate, "claim": op_claim, "heartbeat": op_heartbeat,
    "release": op_release, "complete": op_complete, "reap": op_reap, "requeue": op_requeue,
    "list": op_list, "next": op_next, "dlq": op_dlq, "verify": op_verify,
}
WRITES_REMOTE = {"claim", "heartbeat", "release", "complete", "reap", "requeue"}


def add_parser(commands):
    """Attach the queue subcommand tree to research.py's parser."""
    queue = commands.add_parser("queue", help="Circular hypothesis queue with Git-atomic locks")
    actions = queue.add_subparsers(dest="action", required=True)

    def shared(parser, *, agent=True, remote=False):
        if agent:
            parser.add_argument("--agent", required=True, help="stable agent id, e.g. claude-alice or codex-bob")
        if remote:
            parser.add_argument("--branch", default="main", help="shared branch holding the queue")
            parser.add_argument("--offline", action="store_true", help="commit locally without fetching or pushing")
        return parser

    started = actions.add_parser("init", help="Create the queue folder and config")
    started.add_argument("--dispatch-mode", choices=DISPATCH_MODES, default="ring")

    themes = actions.add_parser("ideas", help="Find lightly covered mechanical topics and prior attempts")
    themes.add_argument("--topic", help="focus on one topic, e.g. M14")
    themes.add_argument("--count", default=3, type=int)
    themes.add_argument("--template", action="store_true", help="print editable JSON for a proposal batch")

    made = shared(actions.add_parser("generate", help="Draft, preview or register a desk-research batch"))
    made.add_argument("--from-file", type=Path, help="JSON array of proposals, previews by default")
    made.add_argument("--title", help="start a draft only, with --topic")
    made.add_argument("--topic", help="mechanical topic ID for a new draft")
    made.add_argument("--hypothesis-id", help="unused hypothesis ID for a new draft")
    made.add_argument("--priority", type=int, default=50)
    made.add_argument("--branch", default="main")
    made.add_argument("--retries", type=int, default=5)
    mode = made.add_mutually_exclusive_group()
    mode.add_argument("--publish", action="store_true", help="register and push the batch atomically")
    mode.add_argument("--offline", action="store_true", help="register and commit only in a clean offline clone")

    taken = shared(actions.add_parser("claim", help="Atomically claim the next item"), remote=True)
    taken.add_argument("--retries", type=int, default=5, help="compare-and-swap attempts before giving up")

    beat = shared(actions.add_parser("heartbeat", help="Renew the lease and record progress"), remote=True)
    beat.add_argument("queue_id")
    beat.add_argument("--state", choices=LOCK_STATES, default=None)
    beat.add_argument("--run-path", dest="run_path", default=None, help="experiments/<id>/runs/<run-id>")

    freed = shared(actions.add_parser("release", help="Return an item to the ring or the dead-letter queue"), remote=True)
    freed.add_argument("queue_id")
    freed.add_argument("--reason", choices=RELEASE_REASONS, required=True)
    freed.add_argument("--note", default="")
    freed.add_argument("--force", action="store_true", help="override another agent's lock; always audited")

    done = shared(actions.add_parser("complete", help="Finish an item on reviewed evidence"), remote=True)
    done.add_argument("queue_id")

    shared(actions.add_parser("reap", help="Expire stale leases back to the ring"), remote=True)

    back = shared(actions.add_parser("requeue", help="Return a dead-letter item to the ring"), remote=True)
    back.add_argument("queue_id")
    back.add_argument("--note", default="")

    for name, help_text in (("list", "Show the ring, cursor and live locks"),
                            ("next", "Show the next claimable item without locking"),
                            ("dlq", "List dead-letter entries"),
                            ("verify", "Check queue invariants")):
        shared(actions.add_parser(name, help=help_text), agent=False)
    return queue


def run(args, root=ROOT):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    operation = OPERATIONS[args.action]
    if hasattr(args, "agent"):
        require(re.fullmatch(AGENT_ID, args.agent), "invalid agent id")
    if hasattr(args, "queue_id"):
        require(re.fullmatch(QUEUE_ID, args.queue_id), "invalid queue id")
    if args.action in WRITES_REMOTE or getattr(args, "publish", False) or getattr(args, "offline", False):
        if args.offline:
            require(not checked(root, "status", "--porcelain"), "offline rehearsal requires a clean clone")
            lines = operation(root, args)
        else:
            lines = online(root, args, operation)
    else:
        lines = operation(root, args)
    for line in lines:
        print(line)
