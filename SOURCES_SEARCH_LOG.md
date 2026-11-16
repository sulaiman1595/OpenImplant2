# SOURCES SEARCH LOG (historical)

Kept for the record. Written during Phases 0-3; parts of it are out of date (for example
"chapters not yet read" for the Hoessinger thesis: the sections used were read later).
The current, authoritative table is SOURCES.md.

Searched 2026-11-14. This session could read web pages but could not download files
(network allowlist), so **nothing below is saved in ./refs yet** except the items marked
"in refs". "Free" means the full text was openly reachable on the date searched.

## In hand
| Source | Where | Status |
|---|---|---|
| lunasrim 1.0.0 (code, docs, 46 TRIM + 26 SR reference cases) | third_party/LunaSRIM-main | in repo, pinned (see INVENTORY.md) |
| SRIM-2013 Pro package (TRIM.exe, SRModule.exe, help, data) | user upload | used as second oracle |
| Crystal-TRIM manual (Cms.pdf) | refs/Cms.pdf | in refs |
| Notes on contradictions inside SRIM's own documents | refs/SRIM_DOC_CONTRADICTIONS.md | in refs (settled by lunasrim) |

## Free full texts found (to download into ./refs)
| Source | URL | Use | Checked |
|---|---|---|---|
| R. Wittmann, PhD thesis, TU Wien, ch. 3 | https://www.iue.tuwien.ac.at/phd/wittmann/node8.html | BCA, Hobler stopping (Table 3.3), Kinchin-Pease + recombination (Table 3.4), split/reuse | read earlier in full |
| A. Hössinger, PhD thesis, TU Wien (MCIMPL) | https://www.iue.tuwien.ac.at/phd/hoessinger/node4.html | Crystal partner selection, empirical electronic stopping, thermal vibration, damage accumulation, amorphization, de-channeling, molecular ions, trajectory split/reuse, parallelization | contents page read; chapters not yet read |
| W. Bohmayr, PhD thesis, TU Wien (1996) | https://www.iue.tuwien.ac.at/phd/bohmayr/node5.html | Trajectory-split method, amorphization model, SIMS comparisons | abstract read only |
| Hobler, Pötzl, Gong, Ryssel, SISDEP 4 (1991), "Two-Dimensional Monte Carlo Simulation of Boron Implantation in Crystalline Silicon" | https://in4.iue.tuwien.ac.at/pdfs/sisdep1991/pdfs/Hobler_41.pdf | Hobler local + impact-parameter stopping with fitted values for B, Debye vibrations, neighbour search, native oxide | summary read |
| Hössinger & Selberherr, "Accurate Three-Dimensional Simulation of Damage Caused by Ion Implantation" (MSM 99) | https://briefs.techconnect.org/wp-content/volumes/MSM99/pdf/T2203.pdf | Follow-each-recoil damage, recombination and amorphization probabilities (equations, no numeric values) | summary read |
| Cai, Grønbech-Jensen, Snell, Beardmore, "Phenomenological electronic stopping-power model for MD and MC simulation of ion implantation into silicon" | arXiv physics/9901056 | Effective-charge stopping model | listed by search; page not opened (blocked here) |
| Cai et al., "Simulation of phosphorus implantation into silicon with a single-parameter electronic stopping power model" | https://arxiv.org/pdf/physics/9901057 | Same model for P | listed by search; not opened |
| Beardmore & Grønbech-Jensen, "An efficient molecular dynamics scheme for the calculation of dopant profiles due to ion implantation" | https://arxiv.org/abs/physics/9901054 | Rare-event enhancement, comparison data | listed by search; not opened |
| TU Wien SISDEP/SISPAD proceedings archive | https://in4.iue.tuwien.ac.at/pdfs/ | May hold Tian et al. SISPAD'97 and other UT-MARLOWE / Crystal-TRIM conference papers | archive exists; individual papers not yet located |

## Possibly free, not confirmed
| Source | URL | Note |
|---|---|---|
| UT Austin dissertation "Three-dimensional Monte Carlo simulation of ion implantation" (developed within UT-MARLOWE) | https://repositories.lib.utexas.edu/handle/2152/1101 | record found; download link not confirmed |
| Posselt group papers (Crystal-TRIM) in the HZDR repository | https://www.hzdr.de/publications/Publ-4464 and Publ-3891 | records found; full text not confirmed |

## Abstract only (not sources under rule R3)
OSTI records 428180, 621276, 621277, 541114, 638390, 21208065 (UT-MARLOWE BF2, damage and
amorphous-layer papers); Cambridge MRS Proceedings pages for Posselt, Hobler and Tasch-group
papers. Full citations are in MISSING.md.

## Added 2026-11-14 (supplied by the user, and found for Phase 2)
| Source | Where | Status | Used for |
|---|---|---|---|
| S. Tian, M. F. Morris, S. J. Morris, B. Obradovic, G. Wang, A. F. Tasch, C. M. Snell, "A Detailed Physical Model for Ion Implant Induced Damage in Silicon", IEEE Trans. Electron Devices 45 (1998) 1226-1238 | refs/Tian1998_KADM_IEEE_TED45_1226.pdf | full text, read (13 pages) | Phase 2: BF2 dissociation and energy split (sect. IV-C). Phase 4: the UT-Marlowe kinetic accumulative damage model: hopping rate eq. (1), D = d^2 nu / 6 eq. (2), diffusion time eq. (3), reaction rules, cluster radius eq. (4), Table I (Ed 15 eV, amorphization at 10 % of lattice density, Em 0.45 / 0.55 eV, r0 = 0.4 a, rc = 0.24 a (0.20 a for B), Pa = 0.52 / 0.52 / 0.4 / 0.4 / 0 for As / BF2 / P / Si / B), implant-window ("ion splitting") and shadow-ion methods. Pa and rc are fitted values in the paper: CALIBRATION, valid for those species only. |
| K. Mori, H. Koike, "Three-Dimensional Monte Carlo ion implantation for new material development", JSAP Spring Meeting 2013, 28p-G7-2 | refs/Mori2013_JSAP_28p-G7-2_abstract.pdf | one-page abstract, read | Nothing: no equations or parameters. Only shows that 3-D meshes (hexa/tetra/prism/pyramid) and SiC targets are a goal of a comparable tool. |
| mytrim (Idaho National Laboratory), LGPL 2.1 | third_party/mytrim | downloaded, NOT yet read | Independent C++ TRIM-type code; candidate cross-check for amorphous transport and for 3-D sample geometry (Phase 6). Nothing from it is in the code. |
| A. Hoessinger, dissertation TU Wien, sect. 2.2.4 "Tilt and Twist" | https://www.iue.tuwien.ac.at/phd/hoessinger/node24.html | read through a text extraction of the page (figures not seen) | Phase 2: definition of tilt and twist |
| same, sect. 3.1.1 "One-Dimensional Point Response Functions" | https://iue.tuwien.ac.at/phd/hoessinger/node31.html | read through a text extraction; several equations were cut off in it | Phase 2: moments (3.3)-(3.7), Pearson equation (3.16) and coefficients (3.18)-(3.22). The extraction showed gamma^2 where b0 needs sigma^2; settled by dimensions, the Gaussian limit and a numerical check that the curve returns the four input moments (Gate 2). Closed-form solutions (3.30)-(3.32) and the type conditions (3.23)-(3.29) were cut off and are NOT used: the type is decided from the roots of the denominator and the curve from the differential equation itself. |
| R. Wittmann, dissertation TU Wien, sect. 1.4 | https://www.iue.tuwien.ac.at/phd/wittmann/node6.html | read | Overview of TRIM / MARLOWE / UT-MARLOWE / Crystal-TRIM only; no equations |

## Added for Phase 3a (2026-11-14); all read through text extractions of the web pages, equation images not seen
| Source | Where | Used for |
|---|---|---|
| Hoessinger diss. sect. 2.3.1 | iue.tuwien.ac.at/phd/hoessinger/node26.html | Si: diamond structure, a = 5.4307 A |
| same, sect. 3.3.4 eqs. (3.139)-(3.142) | node45.html | Debye vibration amplitude (garbled in the extraction; form fixed by reproducing Wittmann Table 3.1) |
| same, sect. 4.4.1.2 | node59.html | lattice partner search, simultaneous-collision interval 0.10 a, Gaussian displacement perpendicular to the motion, free flight path |
| same, sect. 4.4.2 | node60.html | asymptotic treatment of collisions |
| same, sect. 4.3 eqs. (4.1)-(4.2) | node55.html | a sourced beam-divergence model (theta = arcsin(k sin(delta/2)), phi = 2 pi l); NOT yet coded, the Phase 2 Gaussian option is still the only one |
| same, sect. 3.3.3.3 and 4.4.3, Table 4.1 | node44.html, node61.html | Hobler stopping model; eqs. (3.127), (3.128) cut off; Table 4.1 contradicts Wittmann Table 3.3 for P and As (y_nl and q exchanged) and F |
| Wittmann diss. sect. 3.1.2-3.1.4, Tables 3.1-3.4 | iue.tuwien.ac.at/phd/wittmann/node8.html | Debye temperatures and amplitudes; Hobler model eqs. (3.16)-(3.23) with (3.17), (3.20) cut off; parameters Table 3.3; recombination Table 3.4 (for Phase 4) |
| Hobler, Poetzl, Gong, Ryssel, SISDEP 4 (1991) | in4.iue.tuwien.ac.at/pdfs/sisdep1991/pdfs/Hobler_41.pdf | simultaneous collisions (momenta added, energy by scaling), p_max = 2.35 A, vibrations perpendicular to the motion; equations garbled in the extraction |
| Cai, Snell, Beardmore, Groenbech-Jensen, arXiv physics/9901057 | arxiv.org/pdf/physics/9901057 | UT-Marlowe/REED single-parameter electronic stopping, eqs. (1)-(11) complete, r_s0 = 1.148 A (BCA). Not coded: it needs the electron density of the silicon crystal, which the paper does not give. |
| Hoessinger, Selberherr, MSM 1999 | briefs.techconnect.org/wp-content/volumes/MSM99/pdf/T2203.pdf | damage / de-channeling probabilities for Phase 4 |

## 2026-11-14 (user's PC, built-in browser; images read, not only page text)
| Source | URL | What was read |
|---|---|---|
| Wittmann diss. sect. 3.1.3 and 3.2.2, Table 3.3 | iue.tuwien.ac.at/phd/wittmann/node8.html | Equation images (LaTeX alt text and the images img298.png, img307.png themselves). Eq. 3.17: dE_nl = N S_e dR [x_nl + x_loc (1 + p_max/a) exp(-p_max/a)]. Eq. 3.20: k = 8 pi hbar a0 sqrt(2) Z1^(7/6) Z2 / ((Z1^(2/3) + Z2^(2/3))^(3/2) sqrt(M1)). Both equal the forms already coded. Text: "four parameters k_corr, a_U, y_nl, q" per ion; a = f a_U/0.3 (eq. 3.21); unit of E in eq. 3.23 not stated; non-local part once, local part per collision for multiple collisions. |
| Hoessinger diss. sect. 3.3.3.3 | iue.tuwien.ac.at/phd/hoessinger/node44.html | Eq. 3.127 (image img363.gif) and 3.128 identical to Wittmann 3.17 / 3.20. p_max listed as an empirical parameter. High-energy extension eqs. 3.134-3.138: S_e = (S_ep^-c + S_eb^-c)^c with Bethe-Bloch S_eb, and x_nl = y_nl (S_e/k)^(2q); as printed, c = 1 is dimensionally inconsistent (probably exponent -1/c); matters only near the MeV limits of Table 3.3; NOT used. |
| Hoessinger diss. sect. 4.4.3, Table 4.1 | iue.tuwien.ac.at/phd/hoessinger/node61.html | Table 4.1 (same contradictions with Wittmann for P, As, F); c = 1 for all species; multiple collisions: local part once, non-local part per collision (opposite of Wittmann). |

## 2026-11-15
| Source | URL | Result |
|---|---|---|
| Tian et al., SISPAD 1997 | https://in4.iue.tuwien.ac.at/pdfs/sispad1997/00621399.pdf | read in full; notes in refs/TIAN1997_SISPAD_NOTES.md |
| Wittmann et al., B into SiGe (2006/2007) | https://www.iue.tuwien.ac.at/pdf/ib_2007/JB2006_Wittmann_1.pdf | read; no stopping-model details beyond k_L = 1.75 (B in Si) |
| in4.iue.tuwien.ac.at directory indexes (sispad1997, sisdep1993, sisdep1995) | - | HTTP 403: no listing; papers reachable only by file name |
| Hobler et al. JAP 1995; Hobler and Poetzl MRS 1993; Simionescu et al. NIMB 1995 | publisher pages | abstracts only (paywalled); not used |

## 2026-11-16 web search (Phase 5al)
| what | where | result |
|---|---|---|
| Hoessinger diss. sect. 4.4.4, 4.5, 4.5.1 | iue.tuwien.ac.at/phd/hoessinger/node62.html, node63.html, node64.html | read (HTML text; sha256 of node64 starts c48cdeda51bedcf5): several implantation steps = stored damage file as initial damage distribution |
| IMSIL manual / arsenic parameters | web search | not found |
| paywalled papers listed in CONTINUE.md | publisher and repository pages | abstracts only; nothing taken |
| Current, Kawasaki, Hobler, IWJT 2019 slides | nccavs-usergroups.avs.org/wp-content/uploads/JTG2019/JTG719-3-MCurrent-CurrentScientific.pdf | open; text of all 35 slides read; MeV channeling data, no parameters |
| Phase 5ao (2026-11-16): IMSIL manual 2021-09 | tuwien.at/index.php?eID=dumpFile&f=125854 (open) | found; stopping and damage sections read; no arsenic stopping numbers |
| Phase 5ao: Bohmayr dissertation, Tables 2.5, 2.6 | iue.tuwien.ac.at/phd/bohmayr/node37.html, node43.html (tables are images img195.gif, img227.gif) | found; arsenic stopping set and damage parameters read |
| Phase 5ao: Simionescu et al. 1995; Hobler and Poetzl 1993 | sciencedirect.com, cambridge.org, core.ac.uk | abstract pages or access refused; nothing taken |
| survey 2026-11-16: TU Wien dissertations index | iue.tuwien.ac.at/phd/ | Stippel 1993 (sect. 2.4.2 read: no numbers); Bohmayr (sect. 2.8, parts of chapters 5 and 6 read: SIMS figures with stated oxide found, not digitised); Hobler 1988 and Lorenz 2000 listed without link |
| search 2026-11-16: a second large-tilt profile (arsenic / phosphorus, 25-45 deg, SIMS) | web search, two queries | (a) G. Claudio, PhD thesis, University of Surrey 2004, "The effect of tilt angle on ion implanted profiles in silicon" (openresearch.surrey.ac.uk, open access, CC BY-NC-SA): As, Sb, B against tilt angle; SIMS for Sb and B only (abstract page read; the PDF NOT fetched: a file download, the user was asked); (b) MRS Proc. paper "Dependence of profiles of arsenic implanted into silicon on tilt and rotation angles" (cambridge.org): abstract page only, paywalled, nothing taken; (c) UT Austin repository thesis on 3-D Monte Carlo implantation: could not be opened (certificate error) |
| HAL (hal.science), named by the user on 2026-11-16 as an acceptable source | search through the official API api.archives-ouvertes.fr (the web pages and the /document files answer automated requests with a bot-protection block, which is not worked around) | hal-01736079 (the link the user gave): Cristiano et al., NIM B 2006, defect evolution and dopant activation after annealing: outside the as-implanted scope of this code, record read only. Candidates with full text on HAL, NOT read (files blocked): hal-03095123, Julliard et al., SISPAD 2020, "Implant heating contribution to amorphous layer formation: a KMC approach" (LAAS); jpa-00249332, Mueller-Jahreis et al., J. Phys. III 1995, ellipsometric damage parameters, Ar 0.5-2.5 keV in Si. Searches for channeling / SIMS / tilt of B, P, As in silicon: nothing relevant found |
