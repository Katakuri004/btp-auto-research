# Codex setup for CNC turning tool-wear research

## Use this setup first

Open this directory in any agent that can read local files. Follow [the resume instructions](README.md) and [the hypothesis workflow](docs/research-workflow.md). The queue and validator require only Python 3.10+ with its standard library. Codex desktop and repo skills support public literature work. Other agents can read the same Markdown instructions and records.

The historical public-data test using Vicomtech requires NumPy as documented in [its report](knowledge/reviews/public-benchmark.md). The ExtraDrey workbook models use Python's standard library. The image checks require separate dependencies listed below. MiKTeX or TeX Live with PDFLaTeX, BibTeX and the packages listed in the source can build the proposal. CAD, ANSYS and lab software apply only to approved attempt plans. The core workflow has no required plugin or account.

Zotero is useful when the team has legally obtained PDFs. Start with Zotero's local library or put those PDFs in `refs/`. The [Zotero MCP connector](https://github.com/54yyyu/zotero-mcp) is optional. Its local mode requires Zotero running with local API access enabled. See the commented example in `config/codex-config.example.toml`.

The [paper-search MCP server](https://github.com/openags/paper-search-mcp) offers broader metadata search and documents an optional Sci-Hub path. The default setup uses public search and direct registries. If you add the server later, allowlist specific metadata search tools and get full texts directly from legal sources. Keep API keys and institutional credentials outside the project.

## Parallel work

Use the [team guide](docs/parallel-queue-guide.md) before editing the queue. The [hypothesis design guide](docs/hypothesis-design.md) has a copyable generator prompt. A queue clone needs a clean checkout, Git author identity and push access to the same origin as the other workers. Keep draft batches outside that checkout. Read-only checks and previews need no remote credentials.

## Reproduce the proposal calculations

For a clean clone use Python 3.12, full Git history and the repository root. The ordinary offline tests run without a GPU, account, workbook or image archive. The commands below reproduce existing computations. Register a new plan to change a rule, input or comparison.

```powershell
py -3.12 scripts/research.py check
py -3.12 -m unittest discover -s scripts
py -3.12 -m unittest discover -s .agents/skills/verify-claims/scripts
py -3.12 scripts/paired_gain.py
py -3.12 scripts/probe_order.py
py -3.12 scripts/rotational_margin.py --panel experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json
```

### Public workbook

Download the [original TUHH workbook](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/e57d3e95-a8f7-4794-a306-94ca4af93fcf/content) once. The three analyses share a pinned digest, and the following example checks it before any use. The acquisition address is external. Computation runs locally. Compare the JSON output with the [rotation](./experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json), [diameter](./experiments/reference-speed-rpm/runs/2026-12-12-02-diameter/diameter.json) and [exposure](./experiments/time-or-distance/runs/2026-12-12-01-held-speed/errors.json) records.

```powershell
$cache = 'data/public/extradrey-v1'
$workbook = Join-Path $cache 'workbook.xlsx'
New-Item -ItemType Directory -Path $cache -Force | Out-Null
if (-not (Test-Path -LiteralPath $workbook)) {
  curl.exe --fail --location --max-filesize 1000000 --max-time 60 --output $workbook https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/e57d3e95-a8f7-4794-a306-94ca4af93fcf/content
  if ($LASTEXITCODE -ne 0) { throw 'Public workbook download failed' }
}
if ((Get-FileHash -LiteralPath $workbook -Algorithm SHA256).Hash -ne '6c44272f394817e4ded071127828b020cb9dbff54a6628c3801c1f60ae9feebb') {
  throw 'Source differs from the registered release'
}
py -3.12 knowledge/reviews/extradrey_rotation.py $workbook
py -3.12 knowledge/reviews/extradrey_diameter.py $workbook
py -3.12 knowledge/reviews/extradrey_exposure_axis.py $workbook
py -3.12 knowledge/reviews/extradrey_equal_output.py $workbook
py -3.12 knowledge/reviews/energy_inversion.py
```

The [matched-output run](experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/REPORT.md) reads only the pinned public workbook. The [power check](experiments/energy-inversion/runs/2026-12-13-01-verification/REPORT.md) uses published numbers built into its script and runs without the workbook.

### Optional public image checks

The three archives total 3,132,344,320 bytes. The [first archive](experiments/extradrey-exposure-baseline/runs/2026-12-12-01-ct017-raw/plan.json) and [remaining pair](experiments/morphology-and-wear-label/runs/2026-12-12-04-pairing/plan.json) plans give official IDs and checksums. Use the TUHH bitstream content links and the documented cache names `CT017_1.tar.part`, `CT018_1.tar.part` and `CT019_1.tar.part`. The suffix permits resumed downloads. Only complete files matching the release checksums are valid. The inventory check needs only Python. The image runs used Python 3.12.10, NumPy 2.5.5 and opencv-python-headless 5.1.0.95 in an isolated local environment. The earlier CT017 MATLAB schema inspector additionally imports h5py 3.16.0.

```powershell
py -3.12 knowledge/reviews/extradrey_mat_inventory.py data/public/extradrey-v1
# In an isolated environment with the versions above, use its Python for the following.
# The checked Windows cache used data/public/extradrey-v1/.venv/Scripts/python.exe.
python knowledge/reviews/ct017_flank_alignment.py data/public/extradrey-v1/CT017_1.tar.part
python knowledge/reviews/ct017_datum_transfer.py data/public/extradrey-v1/CT017_1.tar.part
python knowledge/reviews/extradrey_pairing.py data/public/extradrey-v1
python knowledge/reviews/extradrey_missing_mate.py data/public/extradrey-v1
```

Keep all workbook copies, archives, temporary extracts and lab assignments out of Git. Only the reviewed numerical summaries of public checks belong in the run folders.

### Reproduce the diameter and mode screen

The [calculation](experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/REPORT.md) uses only the committed endpoints, published scale parameters and the Python standard library. Supply a fresh output directory outside Git. Compare its tables with [the recorded summary](experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/summary.json). The second command independently checks the committed tables with a Rayleigh–Ritz solver. It was tested with CPython 3.12.10 and NumPy 2.5.2.

```sh
python scripts/order_mode.py --out ../modal-replay
python experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/independent_check.py
```

### Reproduce the synthetic alert comparison

The [timing study](experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/REPORT.md) and its independent check need only Python. Use a fresh output directory. The second command verifies the committed tables without importing the first program.

```sh
python scripts/wear_alarm.py --out ../alert-replay
python experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/independent_check.py
```

### Reproduce the ten-reading comparison

The [optical spacing test](experiments/wear-grid-offset/runs/2026-12-14-01-sampling/REPORT.md) uses standard-library Python. The first command needs a fresh output directory. The second independently checks the registered tables.

```sh
python scripts/wear_grid.py --out ../grid-replay
python experiments/wear-grid-offset/runs/2026-12-14-01-sampling/independent_check.py
```

## Verify a run on Windows

Run these commands from the project root in PowerShell.

```powershell
$researchCodex = (Get-Command codex.exe -ErrorAction Stop).Source
& $researchCodex --version
& $researchCodex exec --help
py -3.12 .agents/skills/verify-claims/scripts/verify_refs.py refs/library.bib --out knowledge/reviews/ref-check.md
```

On 10 December 2026, the npm PowerShell shim resolved to Codex CLI 0.44.0 and rejected the current `model_reasoning_effort = "max"` configuration. The desktop's bundled `codex.exe` resolved directly and loaded the configuration. On another machine, use the current [official CLI install](https://developers.openai.com/codex/cli) if the executable is unavailable. The verifier uses Python's standard library and contacts Crossref and DataCite for bibliography metadata. Review the claim ledger separately against the paper's cited sections. The current report flags [Insperger's online versus issue year](knowledge/cards/insperger2007delay.md) and the [CNKI-registered Zhao paper](knowledge/cards/zhao2020specific.md), which is outside both queried registries. Keep the flags visible and check any additional warnings.

Use the local Git history to review changes between sessions. Stage only the files you intend to version. The ignore rules cover local experimental data and PDFs. Keep experimental data under `data/` and out of remote folders, tool payloads, and automation prompts.

## Run one literature batch

In the desktop chat, ask Codex to run a dated `$lit-search` batch, card the closest papers, run `$verify-claims`, and finish with `$session-handoff`. Review `knowledge/search-log.md`, `knowledge/SOURCES.md`, and `knowledge/CLAIMS.md` together.

The same batch can run from the CLI. The command assumes an authenticated current CLI. Use a single writer for the ledgers during each run.

```powershell
$researchPrompt = @'
Read AGENTS.md, knowledge/STATE.md, and the last three entries of knowledge/LOG.md.
Run one $lit-search update for CNC turning tool-wear papers since the last completed broad search, or for the past 90 days on the first update. Use the active scope or the proposed scope for an exploratory search. Log the date range, queries and screening decisions. Card up to three relevant legal texts, run $verify-claims, and finish with $session-handoff.
Keep the run to public literature and metadata. Leave data/, docs/research-brief.md, and manuscript/ untouched.
'@
& $researchCodex exec --skip-git-repo-check --sandbox workspace-write -c 'approval_policy="never"' -c 'sandbox_workspace_write.network_access=true' -c 'web_search="live"' $researchPrompt
```

For future scheduled runs, use the same bounded literature prompt and review each run's ledger changes. Scope approval, the lab protocol, final prose, authorship, and submission belong to the research team.
