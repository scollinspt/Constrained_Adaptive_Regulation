# Branchi integration notes

## Working connection

The planned use of Branchi's coupled-network framework is as a dynamical bridge
between external constraints, regulatory coupling architecture, and observable
autonomic coordination. It complements rather than replaces the stochastic
thermodynamics of the Controller-Plant model.

The current integration uses three coordinates:

- **Plasticity** \(\Pi\): inverse magnitude of the damping/coupling configuration.
- **Dynamical stability** \(\lambda_{\max}\): leading real eigenvalue of the
  linearized Jacobian.
- **Criticality measure** \(\Delta_{\mathrm{crit}}\): determinant of the
  linearized Jacobian, used here as a static-bifurcation indicator.

## Current network

For vagal deviation \(z_1\) and sympathetic deviation \(z_2\), the working model is

\[
\tau_i \frac{dz_i}{dt}
= -D_i z_i + \sum_j W_{ij}\tanh(z_j) + h_i(d_t) + \sigma_i\xi_i(t).
\]

The code evaluates a symmetric two-variable case with mutual inhibition:

\[
J =
\begin{pmatrix}
-D & -w \\
-w & -D
\end{pmatrix}.
\]

This gives

\[
\lambda_{\max}=-D+w,\qquad
\Pi=\frac{1}{\sqrt{2(D^2+w^2)}},
\qquad
\Delta_{\mathrm{crit}}=D^2-w^2.
\]

## Iso-stability comparison

The simulation compares:

- State A: \(D=1.0\), \(w=0.8\), \(\Pi=0.5522\),
  \(\lambda_{\max}=-0.2000\).
- State B: \(D=5.0\), \(w=4.8\), \(\Pi=0.1020\),
  \(\lambda_{\max}=-0.2000\).

With the current seed, integration interval, and demand pulse, full-epoch vagal
standard deviations are 0.7743 and 0.3949, respectively. This is a model
illustration of the possibility that a rigid state can have the same local
stability as a more adaptive state while showing a smaller dynamic range.

## Manuscript use

The intended contribution is a two-axis description in which recovery from a
perturbation is not treated as a complete measure of adaptive capacity. A static
recovery metric may need to be paired with a state-diversity or transfer measure
to distinguish stability from flexibility.

The manuscript should not imply that these coordinates alone identify a clinical
state. Their physiological interpretation remains a hypothesis requiring
measurement mapping, held-out perturbations, and suitable null models.

## Open validation work

- Confirm the definition and normalization of \(\Pi\) against the source
  framework.
- Test whether the determinant-based criticality measure is sufficient for this
  parameter space.
- Assess sensitivity to time constants, noise, pulse duration, and random seed.
- Replace the illustrative \(\Pi^*\) plot threshold with a derived or explicitly
  labeled convention.
- Identify empirical measures of transfer and state diversity that are independent
  of ordinary recovery speed.
- Keep the interpretation limited to the two-branch model unless supported by
  broader evidence.
