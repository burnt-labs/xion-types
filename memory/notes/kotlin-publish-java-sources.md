---
title: Kotlin publication recompiles sibling Java sources
type: gotcha
scope: "{kotlin/**,.github/workflows/publish-kotlin.yaml,scripts/ci/kotlin.sh}"
confidence: 0.99
sources: [114]
updated: 2026-12-01
---
`kotlin/java-types/build.gradle.kts` sets its main Java source directory to `../../java/types`.
`scripts/ci/kotlin.sh publish` runs `gradle publishToMavenLocal`, so publishing needs those sources even after the build job produced JARs.
`publish-kotlin.yaml` therefore transfers `java/types/` as `kotlin-java-sources` and restores that sibling path in the publish job.
Uploading only `kotlin/` makes the Java subproject NO-SOURCE and leaves generated Kotlin references unresolved during publication.
Keep this sibling-source artifact contract when restructuring jobs; see [[artifact-publish-workspace-root]].
