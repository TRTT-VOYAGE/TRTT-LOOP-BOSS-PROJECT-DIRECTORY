import json
import re
import unittest
from pathlib import Path
from project_directory.entry_contract import CONTRACT_VERSION, validate_entry


def valid_entry():
    return {
        "schema_version": CONTRACT_VERSION,
        "repository": {
            "full_name": "TRTT-VOYAGE/TRTT-Spider-Project-Directory",
            "repository_id": 1492818842,
            "default_branch": "main",
            "visibility": "public",
            "archived": False,
            "fork": False,
        },
        "classification": {"category": "project_registry", "review_status": "METADATA_ONLY"},
        "evidence": {
            "source_url": "https://api.github.com/repos/TRTT-VOYAGE/TRTT-Spider-Project-Directory",
            "observed_date": "2026-12-19",
            "basis": "Public GitHub repository metadata snapshot supplied by caller.",
        },
    }


class ProjectDirectoryEntryTests(unittest.TestCase):
    def test_valid_entry_passes(self):
        result = validate_entry(valid_entry())
        self.assertEqual(result["decision"], "PASS")
        self.assertEqual(result["accepted_repository"], "TRTT-VOYAGE/TRTT-Spider-Project-Directory")

    def test_result_is_deterministic(self):
        payload = valid_entry()
        self.assertEqual(validate_entry(payload), validate_entry(payload))

    def test_non_object_blocks(self):
        self.assertEqual(validate_entry("private")["reasons"], ["ENTRY_NOT_OBJECT"])

    def test_unknown_top_level_field_blocks_without_echo(self):
        payload = valid_entry()
        payload["private_note"] = "do-not-echo"
        result = validate_entry(payload)
        self.assertEqual(result["decision"], "BLOCK")
        self.assertNotIn("do-not-echo", str(result))

    def test_wrong_schema_version_blocks(self):
        payload = valid_entry()
        payload["schema_version"] = "9.0"
        self.assertIn("UNSUPPORTED_SCHEMA_VERSION", validate_entry(payload)["reasons"])

    def test_non_trtt_repository_name_blocks(self):
        payload = valid_entry()
        payload["repository"]["full_name"] = "someone/other"
        self.assertIn("REPOSITORY_NAME_INVALID", validate_entry(payload)["reasons"])

    def test_boolean_repository_id_blocks(self):
        payload = valid_entry()
        payload["repository"]["repository_id"] = True
        self.assertIn("REPOSITORY_ID_INVALID", validate_entry(payload)["reasons"])

    def test_private_visibility_blocks(self):
        payload = valid_entry()
        payload["repository"]["visibility"] = "private"
        self.assertIn("REPOSITORY_NOT_PUBLIC", validate_entry(payload)["reasons"])

    def test_invalid_repository_flags_block(self):
        payload = valid_entry()
        payload["repository"]["fork"] = "false"
        self.assertIn("REPOSITORY_FLAGS_INVALID", validate_entry(payload)["reasons"])

    def test_unsafe_branch_blocks(self):
        payload = valid_entry()
        payload["repository"]["default_branch"] = "../main"
        self.assertIn("DEFAULT_BRANCH_INVALID", validate_entry(payload)["reasons"])

    def test_invalid_category_blocks(self):
        payload = valid_entry()
        payload["classification"]["category"] = "Project Registry"
        self.assertIn("PROJECT_CATEGORY_INVALID", validate_entry(payload)["reasons"])

    def test_unverified_review_state_is_not_accepted(self):
        payload = valid_entry()
        payload["classification"]["review_status"] = "VERIFIED"
        self.assertIn("REVIEW_STATUS_INVALID", validate_entry(payload)["reasons"])

    def test_evidence_url_must_match_repository_identity(self):
        payload = valid_entry()
        payload["evidence"]["source_url"] = "https://api.github.com/repos/TRTT-VOYAGE/another-repo"
        self.assertIn("EVIDENCE_URL_MISMATCH", validate_entry(payload)["reasons"])

    def test_evidence_url_rejects_non_github_host(self):
        payload = valid_entry()
        payload["evidence"]["source_url"] = "https://evil.example/repos/TRTT-VOYAGE/TRTT-Spider-Project-Directory"
        self.assertIn("EVIDENCE_URL_MISMATCH", validate_entry(payload)["reasons"])

    def test_invalid_evidence_date_blocks(self):
        payload = valid_entry()
        payload["evidence"]["observed_date"] = "19-12-2026"
        self.assertIn("EVIDENCE_DATE_INVALID", validate_entry(payload)["reasons"])

    def test_python_and_schema_agree_on_strict_calendar_date_format(self):
        schema_path = Path(__file__).resolve().parents[1] / "schemas" / "project-directory-entry.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        pattern = re.compile(schema["properties"]["evidence"]["properties"]["observed_date"]["pattern"])
        for value in ("2026-12-19", "2000-01-01", "2099-12-31"):
            self.assertIsNotNone(pattern.fullmatch(value))
            payload = valid_entry()
            payload["evidence"]["observed_date"] = value
            self.assertEqual(validate_entry(payload)["decision"], "PASS")
        for value in ("20261219", "2026-W51-6", "1999-12-31", "2100-01-01", "2026-2-09"):
            self.assertIsNone(pattern.fullmatch(value))
            payload = valid_entry()
            payload["evidence"]["observed_date"] = value
            self.assertIn("EVIDENCE_DATE_INVALID", validate_entry(payload)["reasons"])

    def test_impossible_calendar_date_blocks(self):
        payload = valid_entry()
        payload["evidence"]["observed_date"] = "2026-99-99"
        self.assertIn("EVIDENCE_DATE_INVALID", validate_entry(payload)["reasons"])

    def test_non_string_review_status_blocks_without_crashing(self):
        payload = valid_entry()
        payload["classification"]["review_status"] = ["CODE_AUDITED"]
        self.assertIn("REVIEW_STATUS_INVALID", validate_entry(payload)["reasons"])

    def test_empty_evidence_basis_blocks(self):
        payload = valid_entry()
        payload["evidence"]["basis"] = "   "
        self.assertIn("EVIDENCE_BASIS_INVALID", validate_entry(payload)["reasons"])

    def test_schema_is_closed_and_requires_one_entry(self):
        schema_path = Path(__file__).resolve().parents[1] / "schemas" / "project-directory-entry.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(schema["required"], ["schema_version", "repository", "classification", "evidence"])
        self.assertFalse(schema["properties"]["repository"]["additionalProperties"])


if __name__ == "__main__":
    unittest.main()
