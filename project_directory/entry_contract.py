"""Fail-closed structural validation for a single public project-directory entry."""
from __future__ import annotations
from collections.abc import Mapping
from datetime import date
import re
from typing import Any
from urllib.parse import urlsplit

CONTRACT_VERSION = "1.0.0"
_TOP_LEVEL = {"schema_version", "repository", "classification", "evidence"}
_REPOSITORY = {"full_name", "repository_id", "default_branch", "visibility", "archived", "fork"}
_CLASSIFICATION = {"category", "review_status"}
_EVIDENCE = {"source_url", "observed_date", "basis"}
_REPO_RE = re.compile(r"^TRTT-VOYAGE/[A-Za-z0-9_.-]+$")
_BRANCH_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,127}$")
_CATEGORY_RE = re.compile(r"^[a-z][a-z0-9_]{1,63}$")
_DATE_RE = re.compile(r"^20[0-9]{2}-[0-9]{2}-[0-9]{2}$")
_REVIEW_STATES = {"METADATA_ONLY", "README_REVIEWED", "CODE_AUDITED"}


def _block(reason: str) -> dict[str, Any]:
    return {"decision": "BLOCK", "contract_version": CONTRACT_VERSION, "reasons": [reason]}


def _valid_evidence_url(value: Any, full_name: str) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        owner, repo = full_name.split("/", 1)
    except (ValueError, AttributeError):
        return False
    return (
        parsed.scheme == "https"
        and parsed.netloc == "api.github.com"
        and parsed.path == f"/repos/{owner}/{repo}"
        and not parsed.query
        and not parsed.fragment
        and parsed.username is None
        and parsed.password is None
    )


def validate_entry(payload: Any) -> dict[str, Any]:
    """Validate shape and internal consistency; never fetch or echo supplied data."""
    if not isinstance(payload, Mapping):
        return _block("ENTRY_NOT_OBJECT")
    if set(payload.keys()) != _TOP_LEVEL:
        return _block("ENTRY_FIELDS_INVALID")
    if payload.get("schema_version") != CONTRACT_VERSION:
        return _block("UNSUPPORTED_SCHEMA_VERSION")

    repository = payload.get("repository")
    classification = payload.get("classification")
    evidence = payload.get("evidence")
    if not isinstance(repository, Mapping) or set(repository.keys()) != _REPOSITORY:
        return _block("REPOSITORY_FIELDS_INVALID")
    if not isinstance(classification, Mapping) or set(classification.keys()) != _CLASSIFICATION:
        return _block("CLASSIFICATION_FIELDS_INVALID")
    if not isinstance(evidence, Mapping) or set(evidence.keys()) != _EVIDENCE:
        return _block("EVIDENCE_FIELDS_INVALID")

    full_name = repository.get("full_name")
    if not isinstance(full_name, str) or not _REPO_RE.fullmatch(full_name):
        return _block("REPOSITORY_NAME_INVALID")
    repository_id = repository.get("repository_id")
    if isinstance(repository_id, bool) or not isinstance(repository_id, int) or repository_id <= 0:
        return _block("REPOSITORY_ID_INVALID")
    default_branch = repository.get("default_branch")
    if not isinstance(default_branch, str) or not _BRANCH_RE.fullmatch(default_branch) or ".." in default_branch:
        return _block("DEFAULT_BRANCH_INVALID")
    if repository.get("visibility") != "public":
        return _block("REPOSITORY_NOT_PUBLIC")
    if not isinstance(repository.get("archived"), bool) or not isinstance(repository.get("fork"), bool):
        return _block("REPOSITORY_FLAGS_INVALID")

    category = classification.get("category")
    if not isinstance(category, str) or not _CATEGORY_RE.fullmatch(category):
        return _block("PROJECT_CATEGORY_INVALID")
    review_status = classification.get("review_status")
    if not isinstance(review_status, str) or review_status not in _REVIEW_STATES:
        return _block("REVIEW_STATUS_INVALID")

    if not _valid_evidence_url(evidence.get("source_url"), full_name):
        return _block("EVIDENCE_URL_MISMATCH")
    observed_date = evidence.get("observed_date")
    if not isinstance(observed_date, str) or not _DATE_RE.fullmatch(observed_date):
        return _block("EVIDENCE_DATE_INVALID")
    try:
        date.fromisoformat(observed_date)
    except ValueError:
        return _block("EVIDENCE_DATE_INVALID")
    basis = evidence.get("basis")
    if not isinstance(basis, str) or not basis.strip() or len(basis) > 240:
        return _block("EVIDENCE_BASIS_INVALID")

    return {
        "decision": "PASS",
        "contract_version": CONTRACT_VERSION,
        "accepted_repository": full_name,
        "review_status": review_status,
        "reasons": [],
    }
