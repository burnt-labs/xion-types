---
title: SHA suffixes identify normal composite releases
type: module
scope: scripts/ci/*.sh
confidence: 1.0
sources: [107, 119]
updated: 2026-11-30
---
`auto-tag.yaml` allocates releases as `v0.<xion-major>.<next-patch>-<xion-short7>-<contracts-short7>`; patch numbering advances within each Xion major series.
The SHA pair occupies SemVer's prerelease segment but is present on ordinary repository releases; a hyphen is not a reason to skip publishing.
`scripts/ci/swift.sh` skips only the `0.0.0.dev*` and `0.0.0-dev*` development forms, preserving composite releases.
`scripts/ci/python.sh` removes exactly the trailing two 7-hex SHA segments for PyPI; uniqueness survives because the allocated patch already distinguishes releases.
When changing publisher version filters or normalization, preserve this distinction between source-provenance suffixes and development builds.
See [[release-tag-shell-boundary]] for validation and shell transport of these tags.
