import json
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from grant_assistant import _headings, build_profile, check_grant, extract_document, style_rewrite
from scripts.check_publication import decode_public_text, publication_path_error


class GrantAssistantTests(unittest.TestCase):
    def test_publication_checker_rejects_unknown_binary_type(self):
        self.assertIn("unsupported public file type", publication_path_error(Path("private.docx")) or "")

    def test_publication_checker_allows_tracked_profile_json(self):
        self.assertIsNone(publication_path_error(Path("profiles/author_profile.json")))

    def test_publication_checker_rejects_binary_disguised_as_text(self):
        with self.assertRaisesRegex(ValueError, "not valid UTF-8"):
            decode_public_text(b"\xff\xfe\x00", Path("payload.txt"))

    def test_style_rewrite_is_conservative(self):
        source = "Our approach shows that a lot of families benefit."
        result = style_rewrite(source, {})
        self.assertEqual(result, "Our approach shows that many families benefit.")

    def test_check_reports_missing_sections_and_plans(self):
        result = check_grant("We will conduct a protocol-led evidence synthesis. [1]")
        self.assertEqual(result["planned_claim_count"], 1)
        self.assertTrue(result["has_citation_marker"])
        self.assertIn("background and rationale", result["missing_sections"])

    def test_synthetic_profile_artifact_is_valid_json(self):
        profile = json.loads(Path(__file__).with_name("examples").joinpath("profile.example.json").read_text(encoding="utf-8"))
        self.assertEqual(profile["grant_context"]["application_id"], "EXAMPLE-001")
        self.assertGreater(len(profile["preferred_terms"]), 1)

    def test_markdown_headings_exclude_references(self):
        text = "## 1. Background and rationale\nBody\n## 1. Office for National Statistics (2025) Report.\n## 26. Cochrane Equity Methods (n.d.) PROGRESS-Plus.\n## 2. Aims and objectives\n## 1. Background and rationale"
        self.assertEqual(_headings(text), ["1. Background and rationale", "2. Aims and objectives"])

    def test_profile_uses_explicit_metadata(self):
        parsed = {"backend": "docling", "pages": [None], "text": "## 1. Background\nWe will conduct a review. This may inform policy.", "blocks": []}
        metadata = {"funder": "Example Funder", "programme": "Example Programme", "application_id": "EX-1", "domain": "public health"}
        with patch("grant_assistant.extract_document", return_value=parsed):
            profile = build_profile(Path("example.pdf"), metadata)
        self.assertEqual(profile["grant_context"], {**metadata, "observed_sections": ["1. Background"]})
        self.assertTrue(profile["style"]["require_future_tense"])
        self.assertGreater(profile["style"]["signals_per_1000_words"]["future_planning"], 0)
        self.assertIn("method", profile["style"]["specificity_contract"]["sentence_components"])

    def test_style_rewrite_uses_profile_replacements(self):
        profile = {"replacements": {"a lot of": "many"}}
        self.assertEqual(style_rewrite("A lot of evidence.", profile), "many evidence.")

    def test_check_uses_profile_vocabulary(self):
        profile = {"preferred_terms": [{"term": "evidence synthesis"}], "avoid_terms": ["proves"]}
        result = check_grant("Our evidence synthesis proves the claim.", profile=profile)
        self.assertEqual(result["preferred_terms_used"], ["evidence synthesis"])
        self.assertEqual(result["avoid_terms_found"], ["proves"])

    def test_outline_readiness_contract_preserves_usable_groups_with_gaps(self):
        root = Path(__file__).parent
        paths = [
            root / ".codex" / "skills" / "grant-writing-assistant" / "SKILL.md",
            root / ".claude" / "skills" / "grant-writing-assistant" / "SKILL.md",
            root / "prompts" / "draft-from-outline.md",
        ]
        for path in paths:
            text = path.read_text(encoding="utf-8")
            self.assertIn("READY WITH GAPS", text)
            self.assertIn("counts toward the five-group threshold", text)
            self.assertIn("Missing citations alone", text)
            self.assertIn("Profile vocabulary must not add", text)

    def test_docling_conversion_failure_uses_pypdf_fallback(self):
        source = Path("synthetic.pdf")
        page = MagicMock()
        page.extract_text.return_value = "Synthetic grant content"
        reader = MagicMock()
        reader.pages = [page, page]
        with patch("docling.document_converter.DocumentConverter.convert", side_effect=RuntimeError("conversion failed")), patch("pypdf.PdfReader", return_value=reader):
            parsed = extract_document(source)
        self.assertEqual(parsed["backend"], "pypdf")
        self.assertEqual(len(parsed["pages"]), 2)
        self.assertEqual(parsed["fallback"]["from"], "docling")


if __name__ == "__main__":
    unittest.main()
