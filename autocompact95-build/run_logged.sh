#!/usr/bin/env bash
set -euo pipefail
label="$1"; shift
mkdir -p out/logs
set +e
"$@" 2>&1 | tee "out/logs/${label}.log"
result=${PIPESTATUS[0]}
set -e
printf '%s\n' "$result" > "out/logs/${label}.exit"
exit "$result"
