import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import verify_refs


class VerifyReferencesTest(unittest.TestCase):
    def test_crossref_subtitle_and_issue_year(self):
        doi = "10.1515/zwf-2026-1068"
        fields = {"title": "Sensorvergleich beim Drehen: Bewertung der Informationsqualität",
                  "year": "2026", "author": "Schibsdat, Sebastian", "doi": doi}
        message = {"title": ["Sensorvergleich beim Drehen"], "subtitle": ["Bewertung der Informationsqualität"],
                   "issued": {"date-parts": [[2025]]}, "author": [{"name": "An institution"}, {"family": "Schibsdat"}],
                   "journal-issue": {"published-online": {"date-parts": [[2026]]}}, "DOI": doi}
        with patch.object(verify_refs, "get", return_value={"message": message}):
            result = verify_refs.check("article", fields, None)
        self.assertEqual(result, ("article", "OK", "-", doi, "Crossref"))

    def test_crossref_404_falls_back_to_datacite(self):
        doi = "10.15480/882.17237"
        fields = {"title": "Example dataset", "author": "Schibsdat, Sebastian", "year": "2026", "doi": doi}
        attributes = {
            "titles": [{"title": "Example dataset"}],
            "creators": [{"familyName": "Schibsdat"}],
            "publicationYear": 2026,
            "doi": doi,
        }
        not_in_crossref = HTTPError("https://api.crossref.org", 404, "Not Found", {}, None)
        response = {"data": {"attributes": attributes}}
        with patch.object(verify_refs, "get", side_effect=[not_in_crossref, response]) as request:
            result = verify_refs.check("dataset", fields, None)
        self.assertEqual(result, ("dataset", "OK", "-", doi, "DataCite"))
        self.assertEqual(request.call_count, 2)

    def test_empty_library_returns_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            bib = Path(directory) / "empty.bib"
            bib.write_text("", encoding="utf-8")
            report = Path(directory) / "report.md"
            args = ["verify_refs.py", str(bib), "--out", str(report)]
            with patch("sys.argv", args), redirect_stdout(io.StringIO()):
                status = verify_refs.main()
            self.assertEqual(status, 1)
            self.assertIn("EMPTY", report.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
