#!/usr/bin/env bash
#
# Build a standalone Linux executable with PyInstaller.
# Run from anywhere; the project root is resolved automatically.
#
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

python -m PyInstaller --noconfirm --clean packaging/excel-normalizer.spec

echo
echo "Build complete: $project_root/dist/excel-normalizer/"
echo "Run it with:    ./dist/excel-normalizer/excel-normalizer"
