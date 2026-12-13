# From a mechanical question to a queued test

The goal is a defensible improvement to the [CNC turning proposal](research-proposal.pdf). A queue entry gives one agent a question it can investigate now. It earns a place in the proposal only after the relevant tests, reviews and team decision.

## Give this job to a generator agent

```text
Read AGENTS.md, the current state and the last three log entries.
Act as the hypothesis designer. Run research.py status, coverage, queue list
and queue ideas from scripts/. Choose one weak point in our turning proposal.
Consider at least three distinct mechanisms across subjects. Inspect related
reports including failed attempts. Check the closest turning studies in the
cards and verified claims. Search for evidence that would make each idea
redundant. Keep only feasible desk tests that could change a decision.
Draft the proposals outside the checkout, preview the batch and report which
ideas you rejected and why. With permission to publish to the team remote,
submit the batch using queue generate --from-file ... --publish.
Leave the items unclaimed. Do not approve your own design or result.
```

## 1. Find a question that matters

Run these from the repository root. Windows can use `py -3.12` in place of `python`.

```sh
python scripts/research.py status
python scripts/research.py coverage
python scripts/research.py queue list
python scripts/research.py queue ideas --count 4
python scripts/research.py queue ideas --topic M07
```

The last two commands read the [mechanical topic map](../knowledge/MECHANICAL-TOPICS.md) and registered hypothesis files. They show prompts and existing work, starting with the least represented subjects. Counts measure coverage, not novelty. Read the latest reports and reviews behind the IDs. Check the [book map](topic-discovery.md), [source cards](../knowledge/cards/) and [claim ledger](../knowledge/CLAIMS.md).

Pick a decision such as when to image an edge, which vibration feature to trust or whether a second cut is worth its cost. For the same decision, try three directions.

| Direction | Mechanical question | Cheapest useful test |
|---|---|---|
| Physical mechanism | Does the proposed change affect heat, contact, deformation or wear distribution? | Derive units and limiting cases. Compare two histories changing just one input. |
| Rival explanation | Could an apparent gain come from geometry, timing, deposits or inspection error? | Freeze the wear state and deliberately vary the suspected confounder. |
| Decision reliability | Could a better average hide a failed insert or missed warning? | Score common visits, hold out whole inserts and vary tolerances set independently of outcomes. |

Use AI or computation when it resolves a specific ambiguity. Include a simple control, identical data access and a way to remove the added component. A new algorithm name alone is insufficient.

## 2. Challenge novelty before registration

1. Express the proposed difference in one sentence with **process, intervention, comparator, outcome and independent unit**. Read the nearest prior study, including its measurement timing. Distinguish turning from milling, maximum width from mean VB and repeated visits from independent inserts.
2. Search using [the literature workflow](../.agents/skills/lit-search/SKILL.md) and [novelty checks](../.agents/skills/gap-to-novelty/SKILL.md). Combine the mechanism and outcome with synonyms for turning, the comparator and a plausible failure. Give the integrator the exact queries, access level, hit counts and strongest contrary source. New claims need verification and integration before a queue item can cite them.
3. Compare against existing attempts, including dropped work. Reject a duplicate or name what new evidence would change a previous decision. If another paper has answered the question, use it as a control or narrow the question. Preserve unresolved novelty as a search task. Never label an untested idea a discovery.
4. Prefer a candidate with a useful consequence in **both** directions and a cheap, discriminating check. A control that can eliminate an expensive measurement can outrank a more ambitious model. Send unresolved equipment, permissions or private inputs to the integrator as holds. Split off a genuinely independent desk question if one exists.

## 3. Submit a batch

Start with an editable JSON array. Save it **outside the checkout** to keep the queue checkout clean. Use UTF-8. Here `../turning-ideas.json` is an example draft path. Choose a fresh filename.

```sh
python scripts/research.py queue ideas --count 3 --template > ../turning-ideas.json
```

In Windows PowerShell 5.1 pipe the output into `Set-Content -Encoding utf8 ../turning-ideas.json` instead of redirecting to UTF-16. To start from a title use `queue generate --agent designer-lee --title "Your question" --topic M07`. This prints a draft only.

| Required fields | What the next agent needs |
|---|---|
| `id`, `title`, `topic`, `priority` | Unused lowercase slug with hyphens, specific question, existing M01–M19 topic, positive integer. The default ring uses array order. Priority mode picks the smallest priority. |
| `baseline`, `evidence` | Existing shared document in `docs/` or `knowledge/reviews/` and a list of distinct verified claim IDs. Read each source and explain its relevance. |
| `mechanism`, `prediction`, `rival` | Explain what could change, which way the observation should move and what else could produce the same sign. |
| `closest_work`, `novelty_test` | Name the closest evidence, what it leaves open, and the comparison or search that could refute the proposed contribution. |
| `control`, `metric`, `falsifier` | Give the matched comparator, units, independent unit and a result that would overturn the prediction. Freeze numerical boundaries and inconclusive cases in the plan. |
| `mode`, `resources` | One of `analytic`, `synthetic`, `public-data`, `literature`. Name accessible inputs, software, compute and new code. No private records or local paths. |
| `proposal_change`, `next_action` | State which pilot or review decision could change, then give one concrete action for the claimant. |

[Example registration](../experiments/order-mode-crossing/hypothesis.json) shows the output. The command supplies `ready` and the queue number. Omit those from drafts.

```sh
python scripts/research.py queue generate --agent designer-lee --from-file ../turning-ideas.json
python scripts/research.py queue generate --agent designer-lee --from-file ../turning-ideas.json --publish
python scripts/research.py queue verify
```

The first command previews the whole batch without touching files. The second writes to the shared branch with a single push. Each accepted idea gets an experiment folder with its own hypothesis, one ring entry and an audit event. Duplicate IDs, normalized duplicate titles, incomplete fields or missing evidence stop the batch. The checker cannot judge semantic overlap, scientific merit or priority. Have the integrator retain the screening rationale and rejected alternatives in the handoff.

## 4. Let another agent test it

Follow the [queue guide](parallel-queue-guide.md). The successful claim reserves the hypothesis. It gives no authority to start physical work. An independent reviewer checks the exact design before execution and the committed evidence afterwards. Preserve the commit hashes when merging. Only the integrator updates common ledgers. Keep negative, inconclusive and blocked outcomes visible.
