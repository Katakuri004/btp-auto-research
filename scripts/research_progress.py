"""Render the public queue and research history without reading private inputs."""

from collections import Counter, defaultdict
from datetime import timedelta, timezone
from html import escape
import re

from research import git, record, require
from research_queue import load_config, load_locks, moment, select


PAGE = "PROGRESS.md"
GRAPHIC = "docs/progress.svg"
IST = timezone(timedelta(hours=5, minutes=30))
UNKNOWN = "Unrecorded"
STAGE = {"claimed": "Claimed", "designed": "Design ready",
         "executed": "Executed", "reviewed": "Reviewed"}
OUTCOME = {"positive": "🟢 Positive", "negative": "🔴 Negative", "inconclusive": "🟠 Inconclusive",
           "invalid": "⚠️ Invalid", "blocked": "⛔ Blocked"}


def text(value):
    """Keep public free text inside a single Markdown table cell."""
    clean = escape(" ".join(str(value).split()), quote=False)
    return re.sub(r"([\\\x60*_\[\]|~])", r"\\\1", clean).replace("@", "&#64;")


def local(value):
    return moment(value, "queue event").astimezone(IST).strftime("%Y-%m-%d %H:%M")


def elapsed(seconds):
    if seconds is None or seconds < 0:
        return UNKNOWN
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return " ".join(f"{v}{unit}" for v, unit in ((hours, "h"), (minutes, "m"), (seconds, "s")) if v) or "0s"


def commit_times(root, runs):
    # One Git query for all pinned commits. Never infer duration from file modification times.
    commits = sorted({r[key] for r in runs for key in ("start", "finish") if r[key]})
    times = {}
    for i in range(0, len(commits), 100):
        batch = commits[i:i+100]
        require(all(re.fullmatch("[0-9a-f]{40}", c) for c in batch), "invalid experiment SHA")
        result = git(root, "log", "--no-walk", "--no-show-signature", "--format=%H %ct", *batch, "--")
        require(result.returncode == 0, "cannot read timing commits, use a full clone")
        for line in result.stdout.splitlines():
            sha, seconds = line.split()
            times[sha] = int(seconds)
    return times


def history(root, hypotheses, items):
    """Publish a queued run only at completion, keeping worker branches free of dashboard edits."""
    active = {x["hypothesis_id"] for x in items if x["state"] != "done"}
    completed = {x["run_path"] for x in items if x["state"] == "done"}
    runs = []
    for slug in hypotheses:
        for path in sorted((root / "experiments" / slug / "runs").glob("*/result.json")):
            folder = path.parent
            rel = folder.relative_to(root).as_posix()
            if slug in active and rel not in completed:
                continue
            plan, result = record(folder / "plan.json"), record(path)
            historical = plan.get("origin") == "historical"
            review = {} if historical or not (folder / "result-review.json").is_file() else record(
                folder / "result-review.json")
            if not historical and review.get("status") not in ("approved", "inconclusive"):
                continue
            outcome = result["outcome"] if historical else review["conclusion"]
            decision = "retest" if review.get("status") == "inconclusive" else result["decision"]
            runs.append(dict(slug=slug, path=rel, date=folder.name[:10], name=folder.name[14:],
                             mode=plan["mode"], outcome=outcome, decision=decision, historical=historical,
                             executor=result.get("executor") or UNKNOWN, reviewer=review.get("reviewer") or UNKNOWN,
                             start=result.get("design_commit"), finish=review.get("result_commit")))
    return sorted(runs, key=lambda r: (r["date"], r["path"]), reverse=True)


def graphic(states, total, tested, count, held, last):
    updated = f"{local(last)} IST" if last else "No events yet"
    labels = [("queued", "Waiting", "#8dd8ff"), ("claimed", "In progress", "#ffd48c"),
              ("done", "Closed in queue", "#6ce0bb"), ("dead", "Needs help", "#ffa999")]
    pieces = []
    for i, (key, title, color) in enumerate(labels):
        x = 32 + i * 254
        pieces.append(f'<text x="{x}" y="99" font-size="44" font-weight="700" fill="{color}">{states[key]}</text>'
                      f'<text x="{x}" y="133" font-size="22">{title}</text>')
    width = round(968 * tested / total) if total else 0
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1032" height="248" viewBox="0 0 1032 248">
<title>Shared queue and research coverage</title>
<rect width="1032" height="248" rx="16" fill="#10273b"/>
<g font-family="Arial,Helvetica,sans-serif" fill="#f5f9fe">
<text x="32" y="37" font-size="17" font-weight="bold" letter-spacing="2" fill="#bbd3e3">SHARED QUEUE · {sum(states.values())} ITEMS</text>
<text x="1000" y="37" font-size="17" text-anchor="end" fill="#bbd3e3">Last queue update · {updated}</text>
{"".join(pieces)}
<path d="M32 158H1000" stroke="#3c566b"/>
<text x="32" y="196" font-size="22" font-weight="bold">{tested} of {total} hypotheses have results</text>
<text x="1000" y="196" font-size="20" text-anchor="end">{count} attempts · {held} on hold</text>
<rect x="32" y="213" width="968" height="10" rx="5" fill="#3c566b"/>
<rect x="32" y="213" width="{width}" height="10" rx="5" fill="#6ce0bb"/>
</g></svg>
'''


def queue_rows(root, items, locks, audits):
    last = {a["queue_id"]: a for a in audits if a["action"] in ("release", "reap")}
    returned = {a["queue_id"]: a for a in audits if a["action"] == "requeue"}
    rows = []
    for item in sorted(items, key=lambda x: x["state"] == "done"):
        q, slug = item["id"], item["hypothesis_id"]
        stage, who, when = "🔵 Waiting", "Unassigned", "—"
        if item["state"] == "claimed":
            lock = locks[q]
            stage = "🟡 " + STAGE[lock["state"]]
            who = text(lock["agent_id"])
            when = f"Updated {local(lock['heartbeat_at'])}<br>Lease ends {local(lock['expires_at'])}"
        elif item["state"] == "dead":
            entry = record(root / "queue/dead-letter" / f"{q}.json")
            stage, who = "🔴 Needs help", "Last · " + text(entry.get("last_agent") or UNKNOWN)
            when = text(entry["reason"])
        elif item["state"] == "done":
            stage = f"[✅ Completed]({item['run_path']}/REPORT.md)<br>{text(item['outcome'])}"
            who = text(item["completed_by"])
            when = local(item["completed_at"])
            if item.get("claimed_at"):
                span = moment(item["completed_at"], q) - moment(item["claimed_at"], q)
                when += f"<br>Held {elapsed(span.total_seconds())}"
        elif not item["attempts"] and q in returned:
            event = returned[q]
            when = f"Requeued {local(event['at'])} · {text(event['note'])}"
        elif q in last:
            event = last[q]
            if event["reason"] == "blocked":
                stage = "🟠 Waiting · blocked"
            when = f"{local(event['at'])} · {text(event.get('note') or event['reason'])}"
            who = "Last · " + text(event.get("previous_owner") or event["agent_id"])
        title = f"[{q} · {item['topic']}](experiments/{slug}/hypothesis.json)<br>{text(item['title'])}"
        publisher = f"{text(item['created_by'])}<br>{local(item['created_at'])}"
        rows.append(f"| {title} | {publisher} | {stage} | {who} | {when} |")
    return rows


def report_tables(runs, times, hypotheses):
    latest, earlier, seen = [], [], set()
    attempts = Counter(r["slug"] for r in runs)
    for r in runs:
        slug, path = r["slug"], r["path"]
        title = text(hypotheses[slug]["title"])
        count = f" · {attempts[slug]} tests" if slug not in seen and attempts[slug] > 1 else ""
        label = f"{r['date']} · {r['mode']} · {r['name']}"
        result = f"{OUTCOME[r['outcome']]} · {r['decision']}"
        if r["start"] and r["finish"]:
            duration = elapsed(times[r["finish"]] - times[r["start"]])
        else:
            duration = UNKNOWN
        reviewer = "Historical" if r["historical"] else f"[{text(r['reviewer'])}]({path}/result-review.json)"
        row = (f"| [{title}](experiments/{slug}/hypothesis.json){count}<br>[{label}]({path}/REPORT.md) "
               f"| {result} | {text(r['executor'])} | {reviewer} | [{duration}]({path}/result.json) |")
        (earlier if slug in seen else latest).append(row)
        seen.add(slug)
    header = ["| Hypothesis and report | Finding · decision | Tested by | Checked by | Elapsed |",
              "|---|---|---|---|---:|"]
    if not latest:
        return ["No reported results yet."]
    lines = header + latest
    if earlier:
        lines.extend(["", f"<details><summary>All {len(earlier)} earlier attempts</summary>", "",
                      *header, *earlier, "", "</details>"])
    return lines


def activity(items, locks, runs):
    published = Counter(x["created_by"] for x in items)
    active = Counter(x["agent_id"] for x in locks.values())
    closed = Counter(x["completed_by"] for x in items if x["state"] == "done")
    tested = Counter(r["executor"] for r in runs)
    checked = Counter(r["reviewer"] for r in runs if not r["historical"])
    counts = [published, active, closed, tested, checked]
    agents = set().union(*counts)
    lines = ["## Who did the work", "",
             "| Agent ID | Published | Holding | Closed | Ran tests | Checked results |",
             "|---|---:|---:|---:|---:|---:|"]
    for name in sorted(agents, key=lambda a: (a == UNKNOWN, -sum(c[a] for c in counts), a)):
        lines.append(f"| {text(name)} | " + " | ".join(str(c[name]) for c in counts) + " |")
    lines.extend(["", "The first three columns count queue items. The last two count attempts. "
                  "These are recorded agent IDs. A shared ID can represent several sessions.",
                  "", "## Progress by day", "",
                  "| Day | Added to queue | Tests recorded | Hypotheses with results so far |",
                  "|---|---:|---:|---:|"])
    by_day = defaultdict(list)
    for r in runs:
        by_day[r["date"]].append(r["slug"])
    added = Counter(local(x["created_at"])[:10] for x in items)
    seen = set()
    for day in sorted(added.keys() | by_day.keys()):
        seen.update(by_day[day])
        lines.append(f"| {day} | {added[day]} | {len(by_day[day])} | {len(seen)} |")
    return lines + ["", "Tests use the date on the attempt folder. A repeat counts as a test, "
                    "but adds no new hypothesis to the last column."]


def render(root):
    config, locks = load_config(root), load_locks(root)
    items = config["items"]
    audits = sorted((record(p) for p in sorted((root / "queue/audit").glob("*.json"))),
                    key=lambda event: event["at"])
    hypotheses = {p.parent.name: record(p) for p in sorted((root / "experiments").glob("*/hypothesis.json"))}
    runs = history(root, hypotheses, items)
    times = commit_times(root, runs)
    tested = {r["slug"] for r in runs}
    outside = hypotheses.keys() - tested - {x["hypothesis_id"] for x in items}
    held = sum(not hypotheses[slug]["ready"] for slug in outside)
    reviewed = sum(not r["historical"] for r in runs)
    states = Counter(x["state"] for x in items)
    outcomes = Counter(r["outcome"] for r in runs)
    dates = [x.get("completed_at", x["created_at"]) for x in items] + [x["heartbeat_at"] for x in locks.values()]
    if audits:
        dates.append(audits[-1]["at"])
    last = max(dates, default=None)
    dispatch = select(config, locks, moment(last, "latest event")) if last else None
    headline = f"**Last queue update** {local(last)} IST (UTC+05:30)." if last else "No queue events yet."
    if dispatch is not None:
        next_item = items[dispatch]
        headline += (f" **Next at that update** [{next_item['id']} · {next_item['topic']}]"
                     f"(experiments/{next_item['hypothesis_id']}/hypothesis.json).")
    lines = ["# RESEARCH PROGRESS", "", f"[![Shared queue and test coverage]({GRAPHIC})](#shared-queue)", "",
             f"**{len(items)} queue items** · {states['queued']} waiting · {states['claimed']} in progress · "
             f"{states['done']} completed · {states['dead']} need help", "",
             f"**{len(tested)} of {len(hypotheses)} hypotheses have results** across {len(runs)} attempts. "
             f"**{held} on hold** awaiting prerequisites. Earlier research is included below.", "",
             "[Queue](#shared-queue) · [Results](#results-by-hypothesis) · [Other ideas](#untested-outside-the-queue) "
             "· [Agents](#who-did-the-work) · [Timeline](#progress-by-day)", "",
             "## Shared queue", "", headline, "",
             "All queue times use IST. Check [how to claim work](docs/parallel-queue-guide.md) "
             "before starting. A saved assignment can expire between updates.", ""]
    if items:
        lines.extend(["| Item and question | Published by · date | Progress | Agent | Last update or reason |",
                      "|---|---|---|---|---|", *queue_rows(root, items, locks, audits)])
    else:
        lines.append("The queue is empty.")
    lines.extend(["", "## Results by hypothesis", "",
                  " · ".join(f"**{outcomes[key]} {key}**" for key in OUTCOME if outcomes[key]) or "No tests recorded.",
                  "", f"**{reviewed} of {len(runs)} tests** have an independent result review. "
                  "Totals include repeat tests. Each row shows the latest test for one hypothesis. "
                  "A positive test supports a specific check. It does not authorize a lab trial.", "",
                  "**Elapsed** runs from the approved design commit to the result commit and includes pauses. "
                  "Open the time to see the resource log. **Held** measures the final queue assignment through closure. "
                  "Neither measures active work. Historical runs predate independent review.", "",
                  *report_tables(runs, times, hypotheses), "",
                  "## Untested outside the queue", ""])
    if outside:
        lines.extend(["| Hypothesis | Status | What needs to happen |", "|---|---|---|"])
        for slug in sorted(outside, key=lambda s: (hypotheses[s]["topic"], s)):
            h = hypotheses[slug]
            state = "Unassigned" if h["ready"] else "On hold"
            lines.append(f"| [{h['topic']} · {text(h['title'])}](experiments/{slug}/hypothesis.json) "
                         f"| {state} | {text(h['next_action'])} |")
    else:
        lines.append("None.")
    lines.extend(["", *activity(items, locks, runs), "", "---", "",
                  "Generated from [queue records](queue/QUEUE.json), [events](queue/audit) and "
                  "[experiment records](experiments). Queue commands update this page automatically. "
                  "Queued results appear when the assignment closes. For other changes, run "
                  "`python scripts/research.py progress` in a full clone. [Project handoff](knowledge/STATE.md)", ""])
    return {PAGE: "\n".join(lines),
            GRAPHIC: graphic(states, len(hypotheses), len(tested), len(runs), held, last)}


def refresh(root, *, check=False):
    files = render(root)
    stale = []
    for name, content in files.items():
        path = root / name
        require(not path.is_symlink() and path.resolve().is_relative_to(root.resolve()), f"unsafe output: {name}")
        if not path.is_file() or path.read_text(encoding="utf-8") != content:
            stale.append(name)
    if check:
        require(not stale, f"stale {', '.join(stale)}. Run python scripts/research.py progress")
    else:
        for name in stale:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(files[name], encoding="utf-8", newline="\n")
    return list(files)
