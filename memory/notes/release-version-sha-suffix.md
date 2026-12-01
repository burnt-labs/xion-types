---
title: Release versions carry source SHAs in the SemVer suffix
type: module
scope: "{.github/workflows/auto-tag.yaml,scripts/ci/*}"
confidence: 0.99
sources: [107, 119]
updated: 2026-12-01
---
Production release tags are `v0.<xion_major>.<patch>-<xion_short7>-<contracts_short7>`.
`auto-tag.yaml` increments the highest patch in the major series; the SHA suffix is provenance, not a reason to skip publication.
`scripts/ci/swift.sh` skips only `0.0.0.dev*` / `0.0.0-dev*`, and its podspec fetches the `v`-prefixed tag.
`scripts/ci/python.sh` removes the two SHA segments for PEP 440/PyPI; the unique patch counter preserves release identity.
Review version filters and registry conversions against this format rather than treating every hyphenated version as an unpublished development build.
