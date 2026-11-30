#!/usr/bin/env bash
# Stamp version and build Python wheel for xion-types.
#
# Usage: python.sh <version>
#
# Arguments:
#   version   Semver string (with or without v prefix)
#
# Outputs:
#   Wheel and sdist in dist/
set -euo pipefail

show_help() {
  sed -n '2,/^set /{ /^#/s/^# \?//p }' "$0"
}

if [[ "${1:-}" == "-h" ]] || [[ "${1:-}" == "--help" ]]; then
  show_help
  exit 0
fi

VERSION="${1:-${VERSION:-}}"
VERSION="${VERSION#v}"

# Release tags are semver with the upstream SHAs as a pre-release suffix
# (0.33.0-202ce1c-3d49b1d), which PEP 440 rejects and PyPI has no way to
# express (no local versions). The patch counter in the tag is already unique
# per release, so drop the SHA suffix; map a trailing -rcN / -aN / -bN to PEP 440.
VERSION="$(printf '%s' "$VERSION" | sed -E 's/-[0-9a-f]{7}-[0-9a-f]{7}$//; s/-(a|b|rc)([0-9]+)$/\1\2/')"

if [[ -z "$VERSION" ]]; then
  echo "Error: version is required" >&2
  show_help >&2
  exit 1
fi

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# Stamp version
sed -i "s/^version = .*/version = \"$VERSION\"/" pyproject.toml
sed -i "s/__version__ = .*/__version__ = \"$VERSION\"/" python/__init__.py
echo "Stamped version: $VERSION"

pip install build twine
python -m build --wheel --sdist
twine check dist/*

# Verify package contents
# List once into a variable: `unzip | grep -q` under pipefail fails with
# SIGPIPE (141) whenever grep exits on the first match of a long listing.
WHEEL_FILES="$(unzip -l dist/*.whl)"
grep -q "xion_types/cosmos/" <<<"$WHEEL_FILES" || { echo "cosmos missing from wheel"; exit 1; }
grep -q "xion_types/xion/"   <<<"$WHEEL_FILES" || { echo "xion missing from wheel"; exit 1; }
echo "Package built and verified: $VERSION"
