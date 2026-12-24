# Project Directory Entry Contract

**Repository:** TRTT-VOYAGE/TRTT-LOOP-BOSS-PROJECT-DIRECTORY  
**Repository ID:** 1492818842  
**Hub role:** PROJECT_REGISTRY_STEWARD  
**Parent authorization:** TRTT-GUP-SPIDER-WEB-ECOSYSTEM-002 — TheRules PR #239  
**Contract version:** 1.0.0  
**Status:** Offline single-entry structural validator; no runtime integration.

## Purpose and ownership

This contract validates the structure of one caller-supplied public project-directory entry. It does not maintain a fleet snapshot, provide a second canonical repository registry, discover repositories, call GitHub, or replace the Discovery Hub. The canonical public repository fleet registry, GUP Core Contract and planner remain owned by the Discovery Hub.

## Entry fields

- repository: public TRTT-VOYAGE full name, positive numeric repository ID, default branch, visibility, archived flag and fork flag.
- classification: a controlled project category and an explicit review level: METADATA_ONLY, README_REVIEWED or CODE_AUDITED.
- evidence: caller-supplied GitHub repository metadata API URL, observed date and short basis statement.

The evidence URL must use the exact public GitHub API host and match the supplied repository owner/name. This is a structural consistency check, not a network request or proof that the URL resolves. The observed date must use the exact YYYY-MM-DD calendar-date form in the contract's supported 20xx year range. Alternative ISO 8601 forms (including compact dates and week dates) are rejected even if Python's date parser can interpret them. Impossible calendar dates are also rejected. Freshness is not independently established.

## Validation and failure behavior

- Closed objects reject unknown or missing fields.
- Only public TRTT-VOYAGE repository identities are accepted.
- Private visibility, invalid identifiers, unsafe branch strings, unsupported review states, mismatched evidence URLs and malformed evidence metadata return stable BLOCK reason codes.
- Caller-supplied values are not echoed in failure output.
- A PASS result reports the supplied repository identity and review-state label; it does not upgrade the review state.

## Trust, privacy and dependency boundaries

- Offline and deterministic; no network, GitHub API calls, credentials, subprocesses, file writes or GitHub mutations.
- No private repository identifiers, names, URLs, metadata or counts are included.
- The caller's visibility and repository ID fields are assertions, not independently verified facts.
- No canonical repository inventory, crawler, discovery engine, scheduler or dashboard is introduced.
- PASS means structural validation only—not provenance, freshness, repository existence, public visibility, authorization, inclusion in the canonical registry, live integration or production readiness.
- Public portfolio links remain navigation only, not technical dependencies.

## Validation commands

~~~sh
python -m compileall -q project_directory tests
python -m unittest discover -s tests -v
python -m json.tool schemas/project-directory-entry.schema.json
~~~

The unit suite covers valid entries, deterministic output, closed schemas, private visibility, malformed identities and flags, unsafe branch values, invalid classifications, mismatched or untrusted evidence URLs, strict date-format parity, impossible calendar dates and empty evidence statements.
