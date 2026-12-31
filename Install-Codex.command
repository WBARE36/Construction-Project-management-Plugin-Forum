#!/bin/sh
set -e
cd "$(dirname "$0")"
if ! command -v codex >/dev/null; then
  echo "Install the Codex CLI first or open START-HERE.html for the example."
  exit 1
fi
if [ ! -f ".codex-plugin/plugin.json" ]; then
  echo "Extract docs/ICPP-Studio.zip into an empty folder and run this installer there."
  exit 1
fi
echo "Adding ICPP Studio from this folder to the local Codex marketplace."
codex plugin marketplace add .
codex plugin add icpp-studio@icpp-local
echo "Start a new Codex session and ask ICPP Studio for the full demo."
