# Codex setup for CNC turning tool-wear research

## Use this setup first

Open this directory in any agent that can read local files. Follow [the resume instructions](README.md) and [the hypothesis workflow](docs/research-workflow.md). The queue and validator require only Python 3.10+ with its standard library. Codex desktop and repo skills support public literature work. Other agents can read the same Markdown instructions and records.

The historical public-data test using Vicomtech requires NumPy as documented in [its report](knowledge/reviews/public-benchmark.md). The ExtraDrey scripts use Python's standard library. MiKTeX or TeX Live with PDFLaTeX, BibTeX and the packages listed in the source can build the proposal. CAD, ANSYS and lab software apply only to approved attempt plans. The core workflow has no required plugin or account.

Zotero is useful when the team has legally obtained PDFs. Start with Zotero's local library or put those PDFs in `refs/`. The [Zotero MCP connector](https://github.com/54yyyu/zotero-mcp) is optional. Its local mode requires Zotero running with local API access enabled. See the commented example in `config/codex-config.example.toml`.

The [paper-search MCP server](https://github.com/openags/paper-search-mcp) offers broader metadata search and documents an optional Sci-Hub path. The default setup uses public search and direct registries. If you add the server later, allowlist specific metadata search tools and get full texts directly from legal sources. Keep API keys and institutional credentials outside the project.

## Verify a run on Windows

Run these commands from the project root in PowerShell.

```powershell
$researchCodex = (Get-Command codex.exe -ErrorAction Stop).Source
& $researchCodex --version
& $researchCodex exec --help
py -3.12 .agents/skills/verify-claims/scripts/verify_refs.py refs/library.bib --out knowledge/reviews/ref-check.md
```

On 10 December 2026, the npm PowerShell shim resolved to Codex CLI 0.44.0 and rejected the current `model_reasoning_effort = "max"` configuration. The desktop's bundled `codex.exe` resolved directly and loaded the configuration. On another machine, use the current [official CLI install](https://developers.openai.com/codex/cli) if the executable is unavailable. The verifier uses Python's standard library and contacts Crossref and DataCite for bibliography metadata. Review the claim ledger separately against the paper's cited sections.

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
