# Research and formalization plan

## Central objective

My working goal is to turn Karasek's qualitative Stress-Disequilibrium Theory
into an explicit, falsifiable mathematical framework. The key claim to formalize is
that restricted decision latitude can change internal regulatory organization even
when measured demand and short-timescale stability appear similar.

## Mathematical work

1. **Open-system entropy bookkeeping**
   - Keep system boundaries explicit.
   - Separate internal entropy production from reservoir exchange.
   - Avoid treating physiological heat-engine metaphors as measured mechanisms.

2. **Bipartite Controller-Plant dynamics**
   - Represent environmental constraints as restrictions on feasible Controller
     transitions rather than as a direct energy source.
   - Track information flow, reservoir dissipation, and Controller entropy
     production.

3. **Slow adaptive reserve**
   - Couple fast stationary regulatory calculations to a slower reserve variable.
   - Examine direction-dependent depletion and recovery.
   - Distinguish a useful hysteresis illustration from a validated physiological
     model.

4. **Plasticity, stability, and criticality**
   - Analyze the coupled autonomic system with separate measures for plasticity,
     local dynamical stability, and distance to a bifurcation.
   - Test the prediction that equal local stability can coexist with different
     state-accessibility or adaptive range.

5. **Empirical translation**
   - Connect latent model quantities to ambulatory HRV, recovery, entropy, and
     variability measures only through stated measurement models.
   - Use simpler linear-relaxation and autonomic-balance alternatives as null
     models.

## Simulation plan

- Maintain one reproducible aggregate figure command.
- Keep each simulation individually runnable.
- Store manuscript figures in `draft/figures/`.
- Check that every numerical value in the manuscript is produced by the checked
  parameterization.
- Add sensitivity and numerical-validation work before submission.

## Publication plan

The first priority is a coherent arXiv manuscript that presents the theory as a
formal reconstruction with testable hypotheses, not as empirical proof of SDT.
Potential journal directions include complex-systems, theoretical-biology, and
occupational- or systems-physiology venues, depending on the final emphasis.

The final manuscript workflow will use Overleaf with a Zotero-managed BibTeX
library. This repository remains the home of code, generated figures, derivation
notes, and revision history; copyright reference files remain local under the
ignored `papers/` directory.

## Open questions

- Which observables provide the clearest independent tests of plasticity and
  stability?
- Is the present TUR observable appropriate for a multipartite sensing-and-control
  cycle?
- Which model claims are consequences of the chosen rates and which are intended as
  general propositions?
- What empirical study design could separate reserve hysteresis from ordinary slow
  recovery?
- How should the theoretical framework connect most clearly to the clinical
  instantiation work on patient-specific causal models?
