#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ -d "$ROOT/../muhr" ]]; then
  MUHR_APP="$ROOT/../muhr"
elif [[ -d "$ROOT/../vawlt" ]]; then
  MUHR_APP="$ROOT/../vawlt"
else
  echo "Muhr app not found. Expected ../muhr or ../vawlt relative to muhr_agents." >&2
  exit 1
fi

cd "$MUHR_APP"

npm install
npm run lint
npm run typecheck
npm run test
npm run check
