# Tian et al., SISPAD 1997 - notes (read in full 2026-11-15)

S. Tian, G. Wang, M. Morris, S. Morris, B. Obradovic, A. Tasch, H. Kennel, P. Packan, C. Magee,
J. Sheng, R. Lowther, J. Linn, C. Snell, "A Computationally Efficient Ion Implantation Damage Model
and Its Application to Multiple Implant Simulations", Proc. SISPAD 1997, pp. 309-312,
doi 10.1109/sispad.1997.621399.
Read from the open SISPAD proceedings archive of TU Wien:
https://in4.iue.tuwien.ac.at/pdfs/sispad1997/00621399.pdf (4 pages, scanned with a text layer;
sha256 of the file as fetched: c1628b4daa6b5d6b84ec4402df2a202f4a8769d571799f01c0ce7d8419022d5a).
The PDF itself is not stored in this repository. Text layer read; equations checked on the rendered
pages where the text layer broke them (eqs. 2 and 3 below are reassembled from broken lines: the
symbols and their definitions are in the running text).

## What the paper gives (its "Kinchin-Pease damage model", default of UT-MARLOWE 4.0)
1. Defect production: energy E deposited in atomic processes per cascade (BCA), converted with the
   modified Kinchin-Pease formula  n = kappa E / (2 E_d),  kappa = 0.8, E_d about 15 eV   (eq. 1).
2. Damage accumulation:  delta n = n f_rec (1 - N / N_alpha)   (eq. 2), N = local defect density,
   N_alpha = critical defect density for amorphisation. f_rec is the fraction surviving both
   intra-cascade and inter-cascade recombination (the paper contrasts this with IMSIL, where f_rec
   covers one cascade and a separate saturation density N_sat is used). In an amorphised region
   N = N_alpha and delta n = 0: the defect density saturates there.
3. Damage dechanneling: defect encountering probability  P = gamma N / N_alpha   (eq. 3).
4. An encountered interstitial is placed in a dumbbell configuration (a random interstitial "can be
   used without significantly changing the simulation results").
5. Amorphisation: when the defect density reaches a critical value in a local region; the critical
   density is 10 % of the lattice density for all species (their ref. [11], Christel et al. 1981).
Parameters: gamma = 0.1 fixed; f_rec = 0.08 (B), 0.4 (P), 0.4 (Si), 0.6 (As), 0.6 (BF2). Fitted to
SIMS with UT-MARLOWE: CALIBRATION (R5), valid for that code's transport and stopping.
Stated validity: implant energies up to 150 keV (As), 100 keV (P), 65 keV (BF2), 50 keV (B),
because eq. 1 assumes locally deposited energy. For larger single-collision energies the paper uses
"an energy dependent parameter": if the energy deposited by one collision exceeds what amorphises a
local region, the deposit there is taken as "a small portion of the critical amorphization energy".
The size of that portion is NOT stated.
Stated results: amorphisation threshold about 1e14 cm^-2 for As and above 5e15 cm^-2 for B at room
temperature; As 100 keV 5e14 gives an amorphous layer of about 1000 A. It remarks that f_rec = 2
for arsenic in IMSIL (their ref. [10], Simionescu et al. 1995) increases the defect number after
recombination. Figures 1-6: SIMS and simulation, on-axis dose series for As 50 keV, P 50 keV,
B 80 keV, BF2 65 keV, and As+B, Si+B dual implants (scan quality poor; not digitised).

## Not stated
- Whether N counts Frenkel pairs or interstitials plus vacancies.
- The size of the "local region" (cell) and the "small portion" above.
- How an amorphous region is traversed (the 1998 paper says: as amorphous silicon).
- The electronic stopping model (refers to earlier UT-MARLOWE papers).

## Bearing on open questions of this project
- In this model the defect density in an amorphous region equals N_alpha = 10 % of the lattice
  density. That supports, but does not prove, reading "the amorphous concentration" of the 1998 paper
  as 10 % of the atom density of point defects (validation/phase5d: f = 0.10, or 0.05 if only
  interstitials are counted).
- It is a second, independently sourced statistical dose model. implant_si now uses the MCIMPL form
  with Wittmann Table 3.4 (f_rec 0.139 / 1.0 / 2.1, N_sat 4e21 / 2e22 / 5e22, dechanneling probability
  (rho_V + rho_I) / rho_a). The UT-MARLOWE form differs: saturation at N_alpha = 5e21 cm^-3 for every
  species, f_rec 0.08 / 0.4 / 0.6, and an encounter probability of at most gamma = 0.1 below
  amorphisation. Not coded yet.
- Its reference [5] is Tian's PhD thesis (UT Austin, May 1997): the likely place for the details the
  1998 paper leaves out (ref. [30] there).
