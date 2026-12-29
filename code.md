# Simulation code notes

## Overview

The Python code produces the three numerical figures used by the working
manuscript. `generate_all_figures.py` is the aggregate entry point; the other
scripts expose their calculations and figure functions and can also run
independently.

All scripts resolve the output location relative to their own repository path, so
they create PDF and PNG files in `draft/figures/` even when launched from another
working directory.

## Modules

### `simulate_autonomic_sdt.py`

This module:

1. Constructs a two-variable vagal-sympathetic Jacobian and calculates plasticity
   \(\Pi\), the leading eigenvalue \(\lambda_{\max}\), and
   \(\Delta_{\mathrm{crit}}\).
2. Integrates the coupled stochastic differential equations by Euler-Maruyama.
3. Applies a matched-noise demand pulse from \(t=15\) to \(t=22\).
4. Compares a high-plasticity state with a constrained state on the same
   iso-stability line.

The checked seed-42 run gives:

- State A: \(D=1.0\), \(w=0.8\), \(\Pi=0.5522\),
  \(\lambda_{\max}=-0.2000\), vagal SD \(=0.7743\).
- State B: \(D=5.0\), \(w=4.8\), \(\Pi=0.1020\),
  \(\lambda_{\max}=-0.2000\), vagal SD \(=0.3949\).

Outputs: `autonomic_network_simulation.pdf` and
`autonomic_network_simulation.png`.

### `simulate_bipartite_markov_sdt.py`

This module defines the four joint Controller-Plant states
\((x,y)\in\{0,1\}^2\). It constructs the continuous-time transition-rate matrix,
solves its stationary distribution, and calculates directional information flow,
Controller reservoir entropy flow, irreversible entropy production, and
informational efficiency.

It also sweeps environmental demand upward and downward while relaxing a slow
adaptive-reserve equation. The resulting figure compares dissipation and
efficiency across demand and decision latitude and displays high-control versus
low-control recovery trajectories.

Outputs: `bipartite_markov_simulation.pdf` and
`bipartite_markov_simulation.png`.

### `simulate_tur_sdt.py`

This module reuses the same four-state rate structure to calculate entropy
production per regulatory cycle and cycle-count precision using current-fluctuation
formulas with a Moore-Penrose pseudoinverse.

For the current demand grid and parameterization, the maximum plotted coherent-cycle
values are approximately 0.83 for high decision latitude and 0.60 for restricted
decision latitude. These values are finite-grid results, not empirical estimates of
\(N_{\mathrm{eff}}\), and the prose should not state that the model currently
saturates near four effective states.

Outputs: `tur_precision_bound.pdf` and `tur_precision_bound.png`.

## Reproduction

Run the complete workflow from the repository root:

```bash
python generate_all_figures.py
```

Run a single component with `simulate_tur_sdt.py`,
`simulate_autonomic_sdt.py`, or `simulate_bipartite_markov_sdt.py`.

The figure functions use fixed grids, parameter values, and random seeds for
repeatable local output. Numerical dependencies are NumPy, SciPy, and Matplotlib.
The random trajectories are repeatable for a fixed package/runtime environment,
while PDF metadata and rendering can vary across platform versions.

## Review points

Before treating the simulations as publication-ready, I need to verify:

- the current-fluctuation estimator and cycle observable used in the TUR model;
- whether numerical claims in the manuscript track the generated parameterization;
- sensitivity to rate parameters, integration step, demand range, and seed;
- whether the slow-reserve equation is intended as a mechanistic model or a
  qualitative illustration; and
- unit, normalization, and sign conventions for all thermodynamic quantities.
