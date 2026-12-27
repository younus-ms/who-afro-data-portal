#!/usr/bin/env bash
# The data snapshot is not in this repository (the source licence forbids redistribution).
# This script checks the toolchain and compiles the build scripts, then prints the build steps.
set -euo pipefail
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo "python3 is required"; exit 1; }
for f in $(find . -name "*.py" -not -path "./.git/*"); do python3 -m py_compile "$f"; done
echo "Build scripts compile cleanly."
echo "Next: fetch the data from the source, then build:"
echo "  python3 build.py"
