# Team memory index

_Generated; do not edit by hand. Read full notes with memory_read._

## convention
- **Artifact-based publishers use the workspace as ROOT** (`artifact-publish-workspace-root`) ["{.github/workflows/publish-*.yaml,scripts/ci/*}"] — Kotlin and Swift publish jobs download language artifacts in

## gotcha
- **Kotlin publication recompiles sibling Java sources** (`kotlin-publish-java-sources`) ["{kotlin/**,.github/workflows/publish-kotlin.yaml,scripts/ci/kotlin.sh}"] — `kotlin/java-types/build.gradle.kts` sets its main Java sour

## module
- **Generation provenance records build inputs and builder artifacts** (`generation-provenance-build-identity`) ["{generation-provenance.json,.github/workflows/release.yaml}"] — `generation-provenance.json` records the resolved upstream c
- **Release versions carry source SHAs in the SemVer suffix** (`release-version-sha-suffix`) ["{.github/workflows/auto-tag.yaml,scripts/ci/*}"] — Production release tags are `v0.<xion_major>.<patch>-<xion_s
