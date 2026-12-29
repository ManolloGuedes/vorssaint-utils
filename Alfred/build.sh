#!/bin/zsh
# SPDX-License-Identifier: GPL-3.0-or-later

# Builds Alfred.app from a branded copy of the sources. Takes the same flags
# as the upstream build.sh, for example --install.
# To run the tests, use the upstream ./build.sh --test.
set -euo pipefail
cd "$(dirname "$0")/.."

# Outside build/, which an upstream build empties.
# Absolute, because build.sh changes folder and then runs itself again.
COPY="$PWD/.build/alfred"
python3 Alfred/brand.py "$COPY"
"$COPY/build.sh" "$@"
echo "✓ Alfred output: $COPY/build/stage"
