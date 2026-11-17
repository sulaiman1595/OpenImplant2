# BENCHMARKS - Phase 1

Measured on the cloud machine used for development: 2 logical cores (x86_64), numba 0.68.1.
Script: benchmarks/bench.py (log: benchmarks/bench_cloud_2core.log). Reference = lunasrim
1.0.0, pure Python, one core.

| Case | Reference | Fast, 1 thread | Fast, 2 threads |
|---|---|---|---|
| B 30 keV into Si, quick (KP) | 208 ions/s | 21,271 ions/s (x102) | 40,576 ions/s (x195) |
| As 50 keV into Si, 7 deg, quick (KP) | 188 ions/s | 20,224 ions/s (x108) | 38,327 ions/s (x204) |
| P 20 keV into Si, full cascades | 7.8 ions/s | 819 ions/s (x105) | 1,574 ions/s (x202) |
| As 100 keV into Si, full cascades | 1.6 ions/s | 179 ions/s (x111) | 343 ions/s (x213) |
| Ar 2 keV into Si, 45 deg, monolayer | 42 ions/s | 4,213 ions/s (x100) | 8,336 ions/s (x198) |

Over the 47 gate cases (2 threads) the speed-up was x112 to x224.

Target of the prompt: at least x50 on 16 threads. Met on one thread here. The 16-thread
figure on the Ryzen 7 7700 has NOT been measured; scaling from 1 to 2 threads is 1.9x, but
8 cores / 16 threads will not scale linearly (shared cache, SMT). Measure it with:

    python benchmarks/bench.py 1 8 16

For comparison, TRIM.exe (under wine, Phase 0) ran 1.0-2.0x faster than lunasrim on the same
cases, so the fast engine is roughly x50-x100 TRIM.exe per thread; that ratio is an estimate
from different runs, not a measurement.

## User's PC (2026-11-14): AMD Ryzen 7 7700, 8 cores / 16 threads, Windows 11

Python 3.13 venv, numba 0.68.1. Log: validation/pc_run/bench.log. Reference = lunasrim
1.0.0 on one core of the same PC.

| Case | Reference | Fast, 1 thread | Fast, 8 threads | Fast, 16 threads |
|---|---|---|---|---|
| B 30 keV into Si, quick (KP) | 546 ions/s | 39,090 (x72) | 266,493 (x488) | 398,211 (x729) |
| As 50 keV into Si, 7 deg, quick (KP) | 504 ions/s | 37,192 (x74) | 243,950 (x484) | 378,449 (x750) |
| P 20 keV into Si, full cascades | 19.9 ions/s | 1,454 (x73) | 10,176 (x512) | 15,031 (x757) |
| As 100 keV into Si, full cascades | 4.3 ions/s | 330 (x77) | 2,278 (x531) | 3,452 (x804) |
| Ar 2 keV into Si, 45 deg, monolayer | 112 ions/s | 6,532 (x58) | 40,652 (x362) | 58,346 (x520) |

- Target of the prompt (at least x50 on 16 threads): met, x520-x804 on 16 threads.
- Scaling of the fast engine from 1 thread: 6.2-7.0x on 8 threads, 8.9-10.5x on 16 threads
  (SMT adds about 45-50 % over 8 threads).
- Per thread the speed-up over lunasrim is lower here (x58-x77) than on the cloud machine
  (x100-x111) because lunasrim itself is 2.6-2.8x faster on this PC, while the fast engine is
  only 1.7-1.9x faster. Absolute fast-engine speed per thread: 1.6-1.8x the cloud machine.
- Over the 47 Gate 1 cases (16 threads, validation/pc_run/gate1.log) the speed-up was x550 to
  x2229. Single runs, no repeat statistics; the PC was otherwise idle but not isolated.

## Crystal engine on the user's PC (2026-11-15): AMD Ryzen 7 7700, 8 cores / 16 threads, Windows 11

Python 3.13.17, numba 0.68.1. Script: benchmarks/bench_crystal.py 1 8 16 (log:
benchmarks/bench_crystal_pc.log). There is no reference engine for the crystal, so these are rates
only. Each case: one first call (numba cache already on disk), then 3 runs per thread count; best
rate, worst in brackets. The results were identical for 1, 8 and 16 threads in every case.

| Case | first call | 1 thread (ions/s) | 8 threads | 16 threads |
|---|---|---|---|---|
| B 15 keV, perfect crystal, 0/0, srim (102,400 ions) | 0.7 s | 1,305 (1,300) | 9,067 (8,770) | 12,742 (12,207) |
| B 15 keV, perfect crystal, 0/0, preset 'boron_imsil' | 0.6 s | 1,202 (1,202) | 8,237 (8,131) | 11,621 (11,050) |
| B 80 keV, perfect crystal, 7/30, srim (51,200 ions) | 1.3 s | 553 (550) | 3,885 (3,769) | 5,772 (5,758) |
| As 50 keV, 5e14, 7/30, dose model (400 steps) | 0.4 s | 3,677 (3,657) | 22,076 (21,719) | 33,744 (32,919) |
| P 140 keV, 5e15, 0/0, dose model, IMSIL stopping, 15 A oxide | 1.2 s | 879 (873) | 5,539 (5,488) | 8,130 (8,107) |
| the same, interstitial mode | 1.3 s | 802 (800) | 5,084 (5,042) | 7,447 (7,442) |
| B 15 keV, 8e15, 1/0, dose model, preset | 0.6 s | 1,677 (1,675) | 10,548 (10,302) | 16,186 (15,999) |

- Scaling from 1 thread: 6.0-7.0x on 8 threads, 9.2-10.4x on 16 threads, as for the amorphous engine.
- The crystal engine is 20-70 times slower per ion than the amorphous one (it searches lattice
  partners at every step and channelled ions travel far): B 15 keV on axis 12,700 ions/s on 16
  threads against about 400,000 ions/s for B 30 keV in amorphous silicon.
- 400 dose steps cost little with the automatic chunk size: a 102,400-ion dose-model run takes 3 s
  (As 50 keV) to 13 s (P 140 keV on axis) on 16 threads.
- The preset stopping is 8-9 % slower than srim; the interstitial mode 8 % slower than the default
  rule.
- Spread between repeats 0-4 %. "First call" is with the compiled code already cached on disk; a
  cold compile (after a kernel change) takes about 15 s more, once.

## 2026-11-16, after the kernel change of Phase 5bh (rotated-lattice option, off by default)
benchmarks/bench_crystal.py 16, old kernel (commit 8eeb9e8) and new kernel run one after the other (validation/phase5bj/
bench_crystal_16.out has the new one): ions/s on 16 threads, old -> new:
B 15 keV perfect srim 11,990 -> 11,907; preset 11,047 -> 10,742; B 80 keV 7/30 5,314 -> 5,259; As 50 keV 5e14 dose model
28,818 -> 28,394; P 140 keV 5e15 7,129 -> 6,893; the same, interstitial mode 6,541 -> 6,447; B 15 keV 8e15 13,637 -> 13,557.
The default path is 1-3 % slower. Both runs are 6-16 % below the table above (2026-11-15): the state of the machine that day.

Phase 6a (2026-11-17, 16 threads, 102,400 primary ions, 400 dose steps): unsplit -> split (10 copies at 3 depths):
B 15 keV 8e15 on axis 7 s -> 15 s; As 180 keV 1e14 10 s -> 34 s; B 15 keV 1e13 4/30 7 s -> 15 s. Gain in the tail: VALIDATION.md.
Default path after the Phase 6a kernel change (bench_crystal.py 16; validation/phase6a/bench_crystal_16.out), Phase 5bj -> now, ions/s:
B 15 keV perfect srim 11,907 -> 11,655; preset 10,742 -> 10,673; B 80 keV 7/30 5,259 -> 5,139; As 50 keV 5e14 28,394 -> 27,850;
P 140 keV 5e15 6,893 -> 6,802; interstitial mode 6,447 -> 6,320; B 15 keV 8e15 13,557 -> 13,325: 1-3 % lower (one run each day).
