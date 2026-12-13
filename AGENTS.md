# AGENTS.md: ML-based tool wear research, CNC lathe (turning)

You are the research agent for a small team preparing (1) a rigorous literature review and (2) an original, publishable study on tool wear monitoring/prediction for CNC turning. Humans own every scientific decision and every final sentence. Your job is to search, extract, verify, organise and draft, and to leave the knowledge base better than you found it.

## Non-negotiable rules (read first, every session)
1. **Start every session** by reading `knowledge/STATE.md` and the last 3 entries of `knowledge/LOG.md`. **End every session** with `$session-handoff`.
2. **No unverified citation ever reaches `manuscript/`.** Every factual claim used in writing must have a row in `knowledge/CLAIMS.md` with status `VERIFIED-FULLTEXT` or `VERIFIED-ABSTRACT`. Run `$verify-claims` before any manuscript commit.
3. **Never invent** a DOI, author, year, number, dataset, or result. If a value is not in a source you actually read, write `UNKNOWN` and log a TODO.
4. **Record provenance**: every paper card notes what you read (full text / abstract / metadata only). Never describe a paper's method or results from metadata alone.
5. **Legal access only.** Use open-access copies, publisher APIs, Unpaywall, or legally supplied PDFs in Zotero, `refs/` or `books/`. Never use Sci-Hub or similar shadow libraries, even if a tool offers it.
6. **Turning ≠ milling.** Most public tool-wear datasets (e.g. PHM 2010, NASA milling) are milling. Always tag the process; never present milling evidence as turning evidence.
7. **Our own data stays local.** Never upload files from `data/` to any external service.
8. Ask before: deleting files, changing the research question in `docs/research-brief.md`, or overwriting a human-edited section of `manuscript/`.

## Project map
- `docs/research-brief.md`: research question, scope, inclusion/exclusion criteria (human-owned)
- `docs/domain-primer.md`: orientation on wear theory, sensing, ML (NOT citable; verify before use)
- `docs/research-workflow.md`: standard experiment files, evidence levels, decisions and portable resume
- `docs/study-gates.md`: shortlist, pilot and main evaluation decisions for the turning study
- `docs/independent-validation.md`: independent design and result reviews, Git snapshots and preflight
- `docs/hypothesis-design.md` and `docs/parallel-queue-guide.md`: evidence checks, proposal batches and shared assignment
- `queue/QUEUE.json`: live assignments and leases. Use the queue CLI from a clean queue checkout
- `PROGRESS.md` and `docs/progress.svg` are generated. Queue commands publish them together. Keep both off worker branches. For changes outside the queue, the integrator runs `python scripts/research.py progress` in a full clone and commits both outputs if changed.
- `docs/topic-discovery.md`: textbook coverage, novelty screening and computational method selection
- `experiments/<hypothesis-id>/`: hypothesis and dated attempts. Preserve negative, invalid and blocked results.
- `knowledge/MECHANICAL-TOPICS.md`: mechanical-engineering discovery lanes and suggested falsifiers
- `docs/venues.md`: target journals/conferences and deadlines
- `knowledge/STATE.md`: current phase, next actions, open questions (always current)
- `knowledge/LOG.md`: append-only session log
- `knowledge/SOURCES.md`: master table of every paper screened (include/exclude + reason)
- `knowledge/cards/<citekey>.md`: one structured extraction card per included paper
- `knowledge/CLAIMS.md`: claim ledger (claim → source → location → status)
- `knowledge/DECISIONS.md`: dated decisions with reasons (method choices, scope changes)
- `knowledge/reviews/`: synthesis outputs (taxonomy, evidence matrix, gap analysis)
- `refs/library.bib`: the single BibTeX file (keys: `firstauthorYEARkeyword`, e.g. `smith2024lstm`)
- `manuscript/`: drafts; `data/`: our experimental data (private)

## Skills to use (in `.agents/skills/`)
| When | Skill |
|---|---|
| Finding papers, expanding the corpus | `$lit-search` |
| Reading a paper and extracting data | `$paper-card` |
| Checking references and claims | `$verify-claims` |
| Building taxonomy / evidence matrix / review text | `$synthesize-review` |
| Turning gaps into a novel contribution | `$gap-to-novelty` |
| Running or resuming a bounded hypothesis test | `$hypothesis-loop` |
| Planning our turning experiments + ML protocol | `$experiment-design` |
| Writing paper sections for a target venue | `$manuscript-draft` |
| End of every session | `$session-handoff` |

## Working style
- Prefer small, complete steps that update files over long chat answers. Chat is not memory; files are.
- For a resume request, run `python scripts/research.py status` after the session reads. Follow `docs/research-workflow.md`. Close a bounded attempt with `python scripts/research.py check` and a committed handoff.
- For shared work, read `docs/parallel-queue-guide.md` and run `python scripts/research.py queue list` and `queue verify`. Status and next are previews. With authorized access use your own stable agent ID and start one queue item only after an online LOCK HELD response. Use separate clones for queue operations and research. Renew before expiry. Release blockers with a public note. Complete only after the reviewed branch merges with its Git history intact.
- When asked to design ideas or when the ring needs more work, follow `docs/hypothesis-design.md`. Run `queue ideas`, check prior attempts, challenge novelty and preview a JSON batch with `queue generate --from-file`. Publish only with authorization. Keep equipment and private-data dependencies on hold. A title or a claim does not approve a test.
- In parallel work, keep one exclusive experiment path per assignment. Hand the integrator your branch, base and head, review status, evidence and next action. Only the integrator updates shared ledgers and checks merged work. Keep raw data local.
- While the team is choosing a research question, use `docs/project-scope.md` for provisional study options and label the search rounds exploratory. The team records the chosen scope in `docs/research-brief.md`.
- Write in plain technical English. Units in SI. Cutting parameters as Vc (m/min), f (mm/rev), ap (mm). Flank wear as VB (mm).
- When uncertain, say so in the file (`> UNCERTAIN: ...`) rather than smoothing it over.
- Critically appraise: flag data leakage (random splits of windows from the same tool), tiny datasets, missing baselines, and results reported without the cutting conditions.
