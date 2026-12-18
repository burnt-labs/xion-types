---
title: Generation provenance records the shared builder instance
type: module
scope: "{generation-provenance.json,.github/workflows/release.yaml,Makefile}"
confidence: 0.99
sources: [129, 130, 131]
updated: 2026-12-18
---
`generation-provenance.json` identifies the release's builder artifact, not a checksum of generated types.
In `.github/workflows/release.yaml:124-170`, the build job saves one Docker image, records its inspected ID and tarball SHA-256, and uploads both provenance and image artifacts.
Every language job loads that same tarball; `Makefile:23-31` reuses the loaded image instead of rebuilding it.
`source_manifest_sha256` hashes `scripts/proto-sources.conf` itself, while resolved upstream commits are recorded separately.
The assembly job downloads provenance and stages it alongside generated directories, so a provenance-only PR can occur without generated-type changes (as in PRs #129–#131).
Review these fields as build/source identity; changed builder hashes alone do not establish a generated API change or source-manifest drift.
