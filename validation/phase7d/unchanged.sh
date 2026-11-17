#!/bin/bash
# Phase 7d, criterion 1: without the variable OPENIMPLANT_PROGRESS every command gives the same output as before the change.
# usage: bash validation/phase7d/unchanged.sh DIR   (DIR holds what was saved BEFORE the change, on commit 3ee1ead, with the
#   same commands as below: X_before/ and X_before.txt for X = run, crystal ("before"), prior, nd, amo; four help texts)
B="$1"; PY=.venv/Scripts/python.exe; unset OPENIMPLANT_PROGRESS
$PY -m openimplant run third_party/LunaSRIM-main/tests/reference/ArSi/TRIM.IN -n 2000 -o "$B/run_after" > "$B/run_after.txt" 2>&1
$PY -m openimplant crystal B 15 5e14 --depth 3000 --tilt 7 --twist 30 --oxide 10 -n 6400 --preset boron_imsil -o "$B/after" > "$B/after.txt" 2>&1
$PY -m openimplant crystal As 30 1e14 --depth 3000 --tilt 0 --twist 0 --oxide 10 -n 6400 --preset arsenic_weak --seed 5 6 --prior-damage "$B/before" --prior-rule continue -o "$B/prior_after" > "$B/prior_after.txt" 2>&1
$PY -m openimplant crystal B 10 1e13 --depth 3000 --no-damage -n 6400 --preset boron_imsil -o "$B/nd_after" > "$B/nd_after.txt" 2>&1
$PY -m openimplant amorphous BF2 30 1e14 --substrate Si --layer SiO2,50 --tilt 7 -n 4000 --seed 3 4 -o "$B/amo_after" > "$B/amo_after.txt" 2>&1
$PY -m openimplant crystal --help > "$B/help_after.txt" 2>&1
$PY -m openimplant run --help > "$B/helprun_after.txt" 2>&1
$PY -m openimplant --help > "$B/help0_after.txt" 2>&1
$PY -m openimplant amorphous --help > "$B/helpamo_after.txt" 2>&1
$PY validation/phase7d/same.py "$B"
