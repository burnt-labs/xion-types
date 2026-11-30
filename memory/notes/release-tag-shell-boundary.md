---
title: Release tags must remain data across workflow shell boundaries
type: gotcha
scope: .github/workflows/*.yaml
confidence: 1.0
sources: [113]
updated: 2026-11-30
---
Release tags originate in attacker-influenceable squash subjects or dispatch inputs; pass them through `env` and quoted shell variables, not `${{ }}` embedded in `run:`.
`auto-tag.yaml` validates the upstream SemVer and two lowercase 7-hex SHAs before creating tags; `publish.yaml` independently validates `v<semver>` before publisher fan-out.
PR #113's accepted input-validation feedback supports checking both boundaries rather than assuming generated tags are trusted.
A real exception remains in `publish.yaml`'s Summary: `if: always()` runs even after validation fails, and its `run:` directly interpolates `inputs.release_tag` as a fallback.
The Summary does not directly depend on `resolve`, so its `needs.resolve.outputs.release_tag` is unavailable; a dispatch input containing shell substitution can reach shell source there.
Review all tag consumers, including reporting/error paths, for this boundary; central validation alone does not protect unconditional downstream steps.
Related release-format contract: [[composite-release-version-semantics]].
