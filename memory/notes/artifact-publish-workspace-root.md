---
title: Artifact-based publishers use the workspace as ROOT
type: convention
scope: "{.github/workflows/publish-*.yaml,scripts/ci/*}"
confidence: 0.99
sources: [112, 119]
updated: 2026-12-01
---
Kotlin and Swift publish jobs download language artifacts into the workspace but check scripts out separately under `repo/`.
Their scripts accept `ROOT` before falling back to `git rev-parse --show-toplevel`; workflows set it to `github.workspace`.
`ROOT` is the parent of `kotlin/` or `swift/`, not the scripts checkout or the language directory itself.
Preserve this explicit root when changing artifact-based publishing: the workspace is not itself a Git checkout.
Kotlin publishing also needs the sibling sources described in [[kotlin-publish-java-sources]].
