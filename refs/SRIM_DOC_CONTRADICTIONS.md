# M0 CONTRADICTIONS: places where the SRIM documents disagree

Each will be implemented as a named option and tested against TRIM.exe (prompt rule).
"Observed" = what the user's TRIM.exe actually printed in the runs done so far.

| # | Topic | Version A | Version B | Observed / note |
|---|---|---|---|---|
| C1 | Replacement collision threshold | Moving atom ends with E1 < **Ed** (ch. 8 p. 8-10, ch. 9 p. 9-34, help12, helpTR20) | Moving atom "must end with less energy than **Efinal**" (Tutorial 4 p. 3; Efinal = 2 eV for Si). The same tutorial repeats version A on p. 4 | With rule A our code gives 26 % replacements in Si; TRIM.exe gives 8 %. Rule B is untested |
| C2 | When a moving atom stops | Recoils followed "until below the lowest displacement energy of any target atom" (ch. 8 p. 8-3, Help1) | Efinal, "an energy below any of the above energies", 2 eV for Si (Tutorial 4 p. 3) | Untested |
| C3 | Damage sum rule | Vacancies = Interstitials + atoms leaving (ch. 8, ch. 9) | Vacancies + Replacements = Interstitials + atoms leaving, hence Displacements = Interstitials + leaving (Tutorial 4 pp. 4, 8) | Ch. 9 Table 9-19 rows (DISP 2, VAC 1, REPL 1, INTER 2) follow version B |
| C4 | Replacement fraction to expect | "may reduce the total vacancies by up to 30 %" | 13 % (ch. 9, W/SiO2/Si); ~10 % (Tutorial 4, P in Si); 70 % in the old example in Help15 (160 disp, 112 repl) | 8 % in Si with TRIM.exe 2013 |
| C5 | Quick vs full damage | "Kinchin-Pease estimates more displacements than TRIM with full recoil cascades" (ch. 9 p. 9-36) | | As 100 keV in Si: quick 1673 vacancies/ion, full 2184. The opposite direction |
| C6 | Cascade size limit | 2000 atoms (helpTR18) | 8000 (Help1); 20 000 (ch. 8); value read from TRIM.cfg (200 000 in this install) | Use TRIM.cfg |
| C7 | Number of layers | "up to eight layers" (ch. 8) | "up to 20" (Tutorial 1 p. 3) | To test with TRIM.exe |
| C8 | Default random seed | 716381 (ch. 8 p. 8-8) | 16381 (Tutorial 3 p. 6) | Cannot be seen from outside |
| C9 | Gas / solid stopping | Differ by < 10 % above 200 keV/amu; CO2 gas uses "gaseous C" (ch. 8 p. 8-12) | Above 500 keV/amu; CO2 gas uses "solid C" (helpTR23) | To test with SR Module |
| C10 | Nuclear stopping in SR Module | Pair-specific values from SNUC03.dat, "slightly different" from the tables (ch. 8 p. 8-35, SR Module help) | Universal ZBL formula (STOP.BAS) | SR Module output = universal formula within 0.2 % for 5 ions into Si |
| C11 | Sputtering target thickness advice | 40-50 A heavy ions, 300-500 A light (ch. 8) | 300 A heavy, 1000 A light (Tutorial 2) | User guidance only |
| C12 | TRIM.IN labels | "Bragg Corr" on the ion line is "not used" (ch. 9 p. 9-5) yet named; stopping-version line labelled 1=2008/0=2003, 1=2006/0=2006, 2=1996/0=2000 in different files; calculation types "6-7 = Neutrons" vs "Types 6 to 8" (Help1) | | Accept all forms on input |
| C13 | Surface vs lattice binding | Es "usually considered to be less than the Lattice Binding Energy" (Tutorial 4 p. 8) | Defaults for Si: Es 4.7 eV, Eb 2 eV (Tutorial 4 p. 2) | Text and defaults disagree; use the inputs as given |
| C14 | Energy bookkeeping | PHONON.txt units printed as "Phonons/(Angstrom-Ion)"; Eb "is assumed to go into phonons" (ch. 8 p. 8-7) | ESUM.BAS counts vacancies x Eb as a channel separate from phonons | TRIM.exe: ionization + phonons = 96-99.9 %; with vacancies x Eb = 100.1-102.2 % |
