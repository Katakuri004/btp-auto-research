---
name: verify-claims
description: Deterministically verify references and claims before anything is written into the manuscript or review. Use this whenever references are added, a draft section is written or edited, the user asks to "check", "verify", "fact-check" or "audit" citations or numbers, before any submission, and at the end of any writing session. Always run it before committing text to manuscript/.
---

# Verify references and claims

Check the bibliography against DOI registries. Verify each factual claim against the specific source passage.

## Step 1: references (script, not judgment)
Run this command from the repository root in PowerShell.
```powershell
py -3.12 .agents/skills/verify-claims/scripts/verify_refs.py refs/library.bib --out knowledge/reviews/ref-check.md
```

The script checks the DOI, title, year and first-author surname in Crossref, and uses DataCite if Crossref returns 404. For entries without a DOI, it can suggest a Crossref candidate for manual review. The script exits nonzero for `REVIEW`, `MISMATCH`, `NOT FOUND`, `ERROR`, or an empty library. Investigate against the original source before citing. For patent publications and other resources that use a non-DOI identifier, check the publisher or issuing office directly and record the link in the source ledger.

## Step 2: claims ledger
`knowledge/CLAIMS.md` format:
```markdown
| id | claim (our words) | citekey | location (page/table/fig/sec) | evidence type | status | checked on |
```
Status values: `VERIFIED-FULLTEXT`, `VERIFIED-ABSTRACT`, `METADATA-ONLY`, `UNVERIFIED`, `REFUTED`.

For each `UNVERIFIED` claim that a draft uses:
1. Re-open the source (Zotero full text or OA PDF). Find the exact location.
2. Check the claim says no more than the source: same numbers, same conditions, same scope (turning vs milling, dataset, split scheme).
3. Set status and location. A verified abstract supports only details stated in that abstract. If the source says something weaker, rewrite the claim to match the source.

## Step 3: manuscript scan
For each file in `manuscript/` touched this session, map each factual claim and citation to `VERIFIED-FULLTEXT` or `VERIFIED-ABSTRACT` in the ledger. Record any blockers in `knowledge/STATE.md`.

## Output
Keep the script's dated metadata report in `knowledge/reviews/ref-check.md`. Record claim and manuscript check totals in `knowledge/STATE.md`.
