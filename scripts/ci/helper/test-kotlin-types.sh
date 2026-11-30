#!/usr/bin/env bash
# Download Kotlin compiler and verify xion-types-kotlin JAR loads correctly.
#
# Usage: test-kotlin-types.sh <jar_search_dir>
#
# Arguments:
#   jar_search_dir   Directory containing the built xion-types-kotlin JAR
#
# Downloads kotlinc and protobuf JARs, compiles a smoke test, and runs it.
set -euo pipefail

show_help() {
  sed -n '2,/^set /{ /^#/s/^# \?//p }' "$0"
}

if [[ "${1:-}" == "-h" ]] || [[ "${1:-}" == "--help" ]]; then
  show_help
  exit 0
fi

JAR_DIR="${1:-}"

if [[ -z "$JAR_DIR" ]]; then
  echo "Error: jar_search_dir is required" >&2
  show_help >&2
  exit 1
fi

# Versions must match kotlin/build.gradle.kts: a compiler older than the one that
# built the JAR cannot read its metadata ("incompatible version of Kotlin"), and
# the generated code needs the protobuf runtime it was generated against.
KOTLIN_VERSION="2.1.0"
PROTOBUF_VERSION="4.31.1"

# Get Kotlin compiler
curl -fsSL "https://github.com/JetBrains/kotlin/releases/download/v${KOTLIN_VERSION}/kotlin-compiler-${KOTLIN_VERSION}.zip" -o kotlin-compiler.zip
unzip -q kotlin-compiler.zip

# Get protobuf JARs
curl -fsSL "https://repo1.maven.org/maven2/com/google/protobuf/protobuf-java/${PROTOBUF_VERSION}/protobuf-java-${PROTOBUF_VERSION}.jar" -o protobuf-java.jar
curl -fsSL "https://repo1.maven.org/maven2/com/google/protobuf/protobuf-kotlin/${PROTOBUF_VERSION}/protobuf-kotlin-${PROTOBUF_VERSION}.jar" -o protobuf-kotlin.jar

# Find JAR
JAR_FILE=$(find "$JAR_DIR" -name "xion-types-kotlin-*.jar" | head -1)
if [[ -z "$JAR_FILE" ]]; then
  echo "No xion-types-kotlin JAR found in $JAR_DIR" >&2
  exit 1
fi

# Compile and run test
cat > TestXionTypes.kt << 'EOF'
import cosmos.bank.v1beta1.Tx
import cosmos.base.v1beta1.CoinOuterClass
fun main() {
    println("Kotlin protobuf types loaded successfully")
    println("Tx: ${Tx::class.java.name}")
    println("Coin: ${CoinOuterClass.Coin::class.java.name}")
}
EOF

kotlinc/bin/kotlinc -cp "$JAR_FILE:protobuf-java.jar:protobuf-kotlin.jar" TestXionTypes.kt -include-runtime -d test.jar
java -cp "test.jar:$JAR_FILE:protobuf-java.jar:protobuf-kotlin.jar" TestXionTypesKt
