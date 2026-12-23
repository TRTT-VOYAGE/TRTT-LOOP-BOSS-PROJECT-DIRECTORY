#!/usr/bin/env python3
"""Offline contract check for one TRTT Spider Web node manifest."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

CONTROL_PLANE = "https://github.com/TRTT-VOYAGE/TRTT-LOOP-BOSS-DISCOVERY"


def validate_document(document: object, expected_node_id: str) -> list[str]:
    errors: list[str] = []
    if not isinstance(document, dict):
        return ["manifest root must be a YAML mapping"]
    expected_top = {
        "schema_version": "1.0.0",
        "node_id": expected_node_id,
        "owner": "TRTT-VOYAGE",
        "human_owner": "ABU TAHER",
        "visibility": "public",
    }
    for key, value in expected_top.items():
        if document.get(key) != value:
            errors.append(f"{key} must equal {value!r}")
    spider = document.get("spider_web")
    if not isinstance(spider, dict):
        errors.append("spider_web must be a mapping")
        spider = {}
    for key, value in {
        "role": "repository-spoke",
        "control_plane": CONTROL_PLANE,
        "fleet_registry_pr": 603,
        "discovery_status": "REPOSITORY_SEARCH_VERIFIED",
        "technical_edge_status": "NOT_RUNTIME_TESTED",
    }.items():
        if spider.get(key) != value:
            errors.append(f"spider_web.{key} must equal {value!r}")
    contract = document.get("operating_contract")
    if not isinstance(contract, dict):
        errors.append("operating_contract must be a mapping")
        contract = {}
    for key in (
        "append_only", "deletion_zero", "owner_review_required",
        "no_credential_exchange", "no_runtime_activation",
        "preserve_repository_ownership_and_release_process",
    ):
        if contract.get(key) is not True:
            errors.append(f"operating_contract.{key} must be true")
    return errors


def main() -> int:
    try:
        import yaml
    except ImportError:
        print("FAIL: PyYAML is required to parse the repository manifest.", file=sys.stderr)
        return 2
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default=".github/TRTT-SPIDER-WEB-NODE.yml")
    parser.add_argument("--expected-node-id", required=True)
    parser.add_argument("--allow-missing", action="store_true")
    args = parser.parse_args()
    path = Path(args.manifest)
    if not path.exists():
        if args.allow_missing:
            print("NOT PRESENT on base branch: synthetic contract tests only.")
            return 0
        print(f"FAIL: manifest not found: {path}", file=sys.stderr)
        return 1
    try:
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        print(f"FAIL: safe YAML parse failed: {exc}", file=sys.stderr)
        return 1
    errors = validate_document(document, args.expected_node_id)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: contract valid; route key repo:{args.expected_node_id}")
    print("Runtime connectivity NOT TESTED; build readiness NOT ESTABLISHED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
