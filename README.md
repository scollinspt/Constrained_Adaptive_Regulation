# Constrained Adaptive Regulation

This repository develops a mathematical and computational formalization of Karasek's
Stress-Disequilibrium Theory (SDT). The working project examines how environmental
demands and restrictions on decision latitude alter physiological coordination,
adaptive reserve, and recovery.

The current framework combines:

- a four-state bipartite Controller-Plant Markov model;
- stochastic-thermodynamic measures of information flow and entropy production;
- a Thermodynamic Uncertainty Relation (TUR) analysis of regulatory precision;
- a fast-slow model of adaptive reserve and recovery hysteresis; and
- a coupled vagal-sympathetic model described by plasticity, dynamical stability,
  and distance-to-criticality coordinates.

The repository contains an early LaTeX paper draft and Python simulations that
generate its numerical figures. The manuscript is intentionally local working
material: final bibliography management, collaboration, and arXiv preparation are
expected to move to Overleaf with Zotero-linked BibTeX.

## Repository layout

- `draft/main.tex`: working manuscript.
- `draft/figures/`: figures generated for the manuscript.
- `notes/main.tex`: mathematical workbook and derivation notes.
- `generate_all_figures.py`: runs all simulation figures.
- `simulate_*.py`: individually runnable simulation modules.
- `code.md`: implementation notes and current model outputs.
- `plans.md`, `Integrating_Branchi.md`, and `publication_strategy.md`: working
  research and publication plans.
- `papers/`: local reference material. This directory is excluded from Git because
  the files may be copyrighted or otherwise unsuitable for public distribution.

## Generate the figures

The simulation scripts require Python 3, NumPy, SciPy, and Matplotlib.

```bash
python generate_all_figures.py
```

All generated PDF and PNG assets are written to `draft/figures/`. A simulation can
also be run independently:

```bash
python simulate_tur_sdt.py
python simulate_autonomic_sdt.py
python simulate_bipartite_markov_sdt.py
```

The manuscript includes the PDF outputs from that directory. PNG files are produced
for previews and other non-LaTeX uses.

## Scientific scope

The code implements illustrative model calculations, not empirical proof of the
underlying physiological theory. Model assumptions, parameter choices, numerical
estimators, and proposed empirical falsification criteria must be reviewed before
submission. The working manuscript states the hypotheses and physical-bookkeeping
limits that govern interpretation.

## Workflow

1. Develop the model and simulations in this repository.
2. Regenerate `draft/figures/` after simulation changes.
3. Build and review the manuscript locally.
4. Transfer the manuscript source and generated figures to Overleaf.
5. Reconcile and format references through Zotero before arXiv or journal submission.

## License and reference material

The repository license covers the original project material it contains. Material in
the locally retained `papers/` directory is not part of that license grant and should
not be committed or redistributed.
