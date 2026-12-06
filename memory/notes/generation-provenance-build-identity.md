---
title: Generation provenance records build inputs and builder artifacts
type: module
scope: "{generation-provenance.json,.github/workflows/release.yaml}"
confidence: 0.99
sources: [125, 126]
updated: 2026-12-06
---
`generation-provenance.json` records the resolved upstream commits and the builder used for a generation run, not a hash of generated language output.
In `release.yaml`, `builder_image_id` comes from Docker image inspection, `builder_archive_sha256` hashes the saved image tarball, and `source_manifest_sha256` hashes `scripts/proto-sources.conf`.
The assembly job downloads this JSON alongside generated artifacts and stages both before deciding whether to create a PR.
Consequently, a provenance-only PR can occur even when regenerated language files are unchanged, as in #125 and #126; assess those fields against their input/artifact meanings rather than inferring missing generated changes.
Related release identity: [[release-version-sha-suffix]].
