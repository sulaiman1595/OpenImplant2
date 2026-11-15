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
