#!/usr/bin/env python3
"""Verify DOI metadata in a BibTeX library against Crossref and DataCite.

Usage:
  python verify_refs.py refs/library.bib --mailto you@uni.edu --out report.md
"""
import argparse
import difflib
import json
from pathlib import Path
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

CROSSREF_API = "https://api.crossref.org/works"
DATACITE_API = "https://api.datacite.org/dois"


def parse_bib(text):
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        start, depth, i = m.end(), 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = text[start:i - 1]
        fields = {}
        for f in re.finditer(r"(\w+)\s*=\s*(\{(?:[^{}]|\{[^{}]*\})*\}|\"[^\"]*\"|\d+)", body):
            fields[f.group(1).lower()] = f.group(2).strip('{}"').strip()
        entries.append((m.group(2), m.group(1).lower(), fields))
    return entries


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    s = re.sub(r"[{}\\]", "", s).lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s).split()


def sim(a, b):
    return difflib.SequenceMatcher(None, " ".join(norm(a)), " ".join(norm(b))).ratio()


def get(url, params=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "toolwear-verify/1.1"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def first_surname(authors):
    if not authors:
        return ""
    a = authors.split(" and ")[0].strip()
    surname = a.split(",")[0] if "," in a else (a.split() or [""])[-1]
    toks = norm(surname)
    return toks[-1] if toks else ""


def crossref_record(message):
    years = set()
    for publication in (message, message.get("journal-issue", {})):
        for field in ("issued", "published-print", "published-online"):
            date_parts = publication.get(field, {}).get("date-parts")
            if date_parts and date_parts[0]:
                years.add(str(date_parts[0][0]))
    titles = message.get("title") or [""]
    subtitle = (message.get("subtitle") or [""])[0]
    if subtitle:
        titles = [*titles, f"{titles[0]}: {subtitle}"]
    # Some deposits list institutional affiliations as author records.
    surname = next((author["family"] for author in (message.get("author") or []) if author.get("family")), "")
    return titles, years, surname, message.get("DOI", ""), "Crossref"


def lookup_doi(doi, contact):
    encoded_doi = urllib.parse.quote(doi, safe="")
    try:
        message = get(f"{CROSSREF_API}/{encoded_doi}", contact)["message"]
        return crossref_record(message)
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
    record = get(f"{DATACITE_API}/{encoded_doi}")["data"]["attributes"]
    titles = [entry["title"] for entry in record.get("titles", []) if entry.get("title")]
    surname = (record.get("creators") or [{}])[0].get("familyName", "")
    return titles, {str(record["publicationYear"])}, surname, record["doi"], "DataCite"


def check(key, fields, mailto):
    title, year = fields.get("title", ""), fields.get("year", "")
    author = fields.get("author", "")
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", fields.get("doi", ""), flags=re.I)
    contact = {"mailto": mailto} if mailto else {}
    try:
        if doi:
            record = lookup_doi(doi, contact)
        else:
            query = {"query.bibliographic": f"{title} {author} {year}", "rows": 1, **contact}
            items = get(CROSSREF_API, query)["message"]["items"]
            if not items:
                return key, "NOT FOUND", "no Crossref match", "", "Crossref"
            record = crossref_record(items[0])
    except urllib.error.HTTPError as error:
        status = "NOT FOUND" if error.code == 404 else "ERROR"
        return key, status, f"HTTP {error.code}", "", "-"
    except (OSError, ValueError, KeyError) as error:
        return key, "ERROR", str(error)[:80], "", "-"

    registered_titles, years, surname, registered_doi, registry = record
    similarity = max((sim(title, candidate) for candidate in registered_titles if candidate), default=0)
    bib_surname = first_surname(author)
    registered_surname = norm(surname)
    problems = []
    if not title or similarity < 0.85:
        problems.append(f"title similarity {similarity:.2f}")
    if not year or year not in years:
        problems.append(f"year {year or 'missing'}, registry: {', '.join(sorted(years)) or 'missing'}")
    if not bib_surname or not registered_surname or bib_surname != registered_surname[-1]:
        problems.append(f"first author {bib_surname or 'missing'}, registry: {surname or 'missing'}")
    if doi and doi.casefold() != registered_doi.casefold():
        problems.append("DOI differs from the registry")
    if problems:
        return key, "MISMATCH", "; ".join(problems), registered_doi, registry
    if not doi:
        return key, "REVIEW", "check the suggested DOI before adding it", registered_doi, registry
    return key, "OK", "-", registered_doi, registry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bib", type=Path)
    ap.add_argument("--mailto")
    ap.add_argument("--out", type=Path, default=Path("ref-check.md"))
    a = ap.parse_args()
    entries = parse_bib(a.bib.read_text(encoding="utf-8-sig"))
    rows = []
    for key, _typ, f in entries:
        rows.append(check(key, f, a.mailto))
        time.sleep(0.5)
    counts = {}
    for _, status, _, _, _ in rows:
        counts[status] = counts.get(status, 0) + 1
    summary = f"Checked {len(rows)} entries. " + ", ".join(f"{key} {value}" for key, value in sorted(counts.items()))
    if not rows:
        summary = "EMPTY: no BibTeX entries to verify."
    with a.out.open("w", encoding="utf-8") as report:
        report.write(f"# Bibliography metadata check ({time.strftime('%Y-%m-%d')})\n\n")
        report.write(f"{summary}\n\nClaim verification is recorded separately in knowledge/CLAIMS.md.\n\n")
        report.write("| Key | Status | Details | Registry DOI | Registry |\n|---|---|---|---|---|\n")
        for key, status, details, doi, registry in sorted(rows, key=lambda row: row[1] == "OK"):
            report.write(f"| {key} | {status} | {details} | {doi} | {registry} |\n")
    print(summary)
    return int(not rows or any(row[1] != "OK" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
