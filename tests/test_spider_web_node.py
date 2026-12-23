import unittest
from scripts.validate_spider_web_node import validate_document, CONTROL_PLANE


def valid_manifest(node_id="TRTT-VOYAGE/example"):
    return {
        "schema_version": "1.0.0",
        "node_id": node_id,
        "owner": "TRTT-VOYAGE",
        "human_owner": "ABU TAHER",
        "visibility": "public",
        "spider_web": {
            "role": "repository-spoke",
            "control_plane": CONTROL_PLANE,
            "fleet_registry_pr": 603,
            "discovery_status": "REPOSITORY_SEARCH_VERIFIED",
            "technical_edge_status": "NOT_RUNTIME_TESTED",
        },
        "operating_contract": {
            "append_only": True,
            "deletion_zero": True,
            "owner_review_required": True,
            "no_credential_exchange": True,
            "no_runtime_activation": True,
            "preserve_repository_ownership_and_release_process": True,
        },
    }


class NodeContractTests(unittest.TestCase):
    def test_valid_contract(self):
        self.assertEqual(validate_document(valid_manifest(), "TRTT-VOYAGE/example"), [])

    def test_rejects_wrong_node_identity(self):
        errors = validate_document(valid_manifest("TRTT-VOYAGE/other"), "TRTT-VOYAGE/example")
        self.assertTrue(any("node_id" in item for item in errors))

    def test_rejects_runtime_activation(self):
        doc = valid_manifest()
        doc["operating_contract"]["no_runtime_activation"] = False
        self.assertTrue(any("no_runtime_activation" in item for item in validate_document(doc, "TRTT-VOYAGE/example")))

    def test_rejects_deletion_permission(self):
        doc = valid_manifest()
        doc["operating_contract"]["deletion_zero"] = False
        self.assertTrue(any("deletion_zero" in item for item in validate_document(doc, "TRTT-VOYAGE/example")))


if __name__ == "__main__":
    unittest.main()
