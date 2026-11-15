#!/bin/bash
# PC run of every gate and the benchmark, in the order of CLAUDE.md. Each log goes to
# validation/pc_run/<name>.log; timings to validation/pc_run/timings.txt.
# usage (from the repository root): bash validation/pc_run/run_all.sh
cd "$(dirname "$0")/../.." || exit 1
PY=.venv/Scripts/python.exe
L=validation/pc_run
: > $L/timings.txt
step() {  # step NAME CMD...
  local name=$1; shift; local s=$(date +%s)
  echo ">>> $name: $*" | tee -a $L/timings.txt
  "$@" > $L/$name.log 2>&1; local rc=$?
  echo "    exit=$rc seconds=$(( $(date +%s)-s ))" | tee -a $L/timings.txt
}
step phase0_rerun   $PY validation/pc_run/phase0_rerun.py
step sequential_46  $PY validation/phase1/sequential_check_v2.py third_party/LunaSRIM-main/tests/reference/*/TRIM.IN
step make_refs      $PY validation/phase1/make_refs.py 0 1 100
step gate1          $PY validation/phase1/gate1.py 10
step determinism    $PY validation/phase1/determinism.py
step gate2          $PY validation/phase2/gate2.py
step gate3          $PY validation/phase3/gate3.py
step gate4          $PY validation/phase4/gate4.py
step gate_cascades  $PY validation/phase4/gate_cascades.py
step gate_kadm      $PY validation/phase4/gate_kadm.py
step bench          $PY benchmarks/bench.py 1 8 16
echo ALL DONE | tee -a $L/timings.txt
