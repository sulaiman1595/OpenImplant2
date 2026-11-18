# paper/ - draft manuscript on OpenImplant 2

Written 2026-11-17 at the user's request ("a research level paper for publication"). A DRAFT: nothing was submitted.

| File | What it is |
|---|---|
| `openimplant2.tex` | the manuscript, plain LaTeX `article` (amsmath, graphicx, booktabs, xcolor, url). NOT compiled here: no TeX engine is on the PC. Compile with pdflatex (twice) or upload the folder to Overleaf |
| `openimplant2.html` | reading copy made from the same source, equations rendered by KaTeX (needs the internet for KaTeX), figures embedded |
| `figures/` | the seven figures as PNG (300 dpi) and PDF, and `figures/data/*.csv` with every plotted value |
| `make_figures.py`, `figlib.py` | make the figures from stored runs and digitised data (no new simulation; Pillow only) |
| `tex2html.py` | makes the reading copy (knows only the LaTeX commands this manuscript uses) |
| `CLAIMS.md` | where every number of the manuscript comes from |

To rebuild: `python paper/make_figures.py` then `python paper/tex2html.py` (from the repository root; the figures need
the cached runs of Phases 5k, 5af, 5bk, 5p, 6b, which are on the PC and not in git).

For the authors to do (marked in red as TODO in the manuscript): names and affiliations; related work; where the code
is available and its licence; funding and declarations, including the statement on AI assistance the journal asks
for; a few author initials and one title in the reference list; the classic references, after reading them.
The default scope (a software-and-validation paper in a neutral layout, no journal style) was chosen without asking.
