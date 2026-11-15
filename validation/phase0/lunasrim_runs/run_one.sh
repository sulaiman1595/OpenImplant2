#!/bin/bash
# run lunasrim on the TRIM.IN of one TRIM.exe reference case
# usage (from validation/phase0):  bash lunasrim_runs/run_one.sh As5_Si
here=$(cd "$(dirname "$0")" && pwd)
c=$1; o=$here/$c; rm -rf "$o"; mkdir -p "$o"
cp "$here/../trimexe_runs/$c/TRIM.IN" "$o/"
cd "$o" && s=$(date +%s) && python3 -I -m lunasrim run TRIM.IN -o out -q > log.txt 2>&1; echo "exit=$? seconds=$(( $(date +%s)-s ))" >> log.txt
