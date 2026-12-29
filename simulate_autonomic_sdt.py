import numpy as np
import matplotlib.pyplot as plt

# ==============================================================================
# 1. Analytical Coordinate Calculator (Equations 12-15)
# ==============================================================================
def compute_coordinates(D1, D2, W11, W12, W21, W22, tau1=1.0, tau2=1.0):
    """
    Computes Plasticity (Pi), Dynamical Stability (lambda_max), and
    Distance to Criticality (Delta_crit) from the linearized Jacobian.
    """
    J = np.array([
        [(-D1 + W11) / tau1, W12 / tau1],
        [W21 / tau2, (-D2 + W22) / tau2]
    ])
    eigvals = np.linalg.eigvals(J)
    lambda_max = float(np.max(np.real(eigvals)))
    delta_crit = float(np.linalg.det(J))
    
    norm_sq = D1**2 + D2**2 + W11**2 + W12**2 + W21**2 + W22**2
    pi = 1.0 / np.sqrt(norm_sq)
    return pi, lambda_max, delta_crit

# ==============================================================================
# 2. Stochastic Differential Equation Simulator (Equation 11)
# ==============================================================================
def simulate_autonomic_network(
    D=1.0, w=0.8, tau1=1.0, tau2=1.0, sigma=0.15,
    dt=0.01, T=45.0, pulse_start=15.0, pulse_end=22.0,
    pulse_amp=1.5, seed=42
):
    """
    Simulates coupled vagal (z1) and sympathetic (z2) dynamics via Euler-Maruyama
    with an environmental demand perturbation h(t) between pulse_start and pulse_end.
    """
    rng = np.random.default_rng(seed)
    steps = int(T / dt)
    t = np.linspace(0, T, steps)
    z = np.zeros((steps, 2))
    
    # Pre-generate Wiener increments for exact noise comparison across states
    dW = rng.normal(0.0, np.sqrt(dt), size=(steps - 1, 2))
    
    for k in range(steps - 1):
        # Contextual demand bias: suppresses vagal tone, drives sympathetic tone
        if pulse_start <= t[k] <= pulse_end:
            h1, h2 = -pulse_amp, +pulse_amp
        else:
            h1, h2 = 0.0, 0.0
            
        dz1 = (-D * z[k, 0] - w * np.tanh(z[k, 1]) + h1) * (dt / tau1) + (sigma / tau1) * dW[k, 0]
        dz2 = (-D * z[k, 1] - w * np.tanh(z[k, 0]) + h2) * (dt / tau2) + (sigma / tau2) * dW[k, 1]
        
        z[k + 1, 0] = z[k, 0] + dz1
        z[k + 1, 1] = z[k, 1] + dz2
        
    return t, z

# ==============================================================================
# 3. Run Parameter Sweep & Trajectory Comparison
# ==============================================================================
# Sweep (D, w) parameter space to map the (Pi, |lambda_max|) plane
D_vals = np.linspace(0.4, 6.0, 60)
w_vals = np.linspace(0.1, 5.8, 60)
Pi_grid, Stab_grid = [], []

for D_i in D_vals:
    for w_j in w_vals:
        if w_j < D_i:  # Stable regime (lambda_max < 0)
            pi_val, lam_val, _ = compute_coordinates(D_i, D_i, 0.0, -w_j, -w_j, 0.0)
            Pi_grid.append(pi_val)
            Stab_grid.append(abs(lam_val))

# Specific comparison states from Proposition 3
pi_A, lam_A, dcrit_A = compute_coordinates(1.0, 1.0, 0.0, -0.8, -0.8, 0.0)
pi_B, lam_B, dcrit_B = compute_coordinates(5.0, 5.0, 0.0, -4.8, -4.8, 0.0)

t, z_A = simulate_autonomic_network(D=1.0, w=0.8, seed=42)
_, z_B = simulate_autonomic_network(D=5.0, w=4.8, seed=42)

print(f"State A (Healthy):   Pi = {pi_A:.4f}, lambda_max = {lam_A:.4f}, Vagal SD = {np.std(z_A[:,0]):.4f}")
print(f"State B (Exhausted): Pi = {pi_B:.4f}, lambda_max = {lam_B:.4f}, Vagal SD = {np.std(z_B[:,0]):.4f}")

# ==============================================================================
# 4. Generate Publication-Quality 3-Panel Figure
# ==============================================================================
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "legend.fontsize": 8.5,
    "figure.dpi": 300
})

fig = plt.figure(figsize=(11, 6.5))
gs = fig.add_gridspec(2, 2, width_ratios=[1.05, 1.2], hspace=0.35, wspace=0.28)

# --- Panel A: 2D (Pi, |lambda_max|) State Plane ---
ax1 = fig.add_subplot(gs[:, 0])
ax1.scatter(Pi_grid, Stab_grid, c="lightgray", s=10, alpha=0.5, label="Accessible $(D, w)$ Parameter Space")
ax1.axhline(abs(lam_A), color="black", linestyle=":", linewidth=1.2, label=f"Iso-Stability Line ($|\\lambda_{{\\max}}| = {abs(lam_A):.2f}$)")
ax1.axvline(0.50, color="navy", linestyle="--", linewidth=1.2, label="Optimal Plasticity Threshold ($\\Pi^*$)")

ax1.scatter([pi_A], [abs(lam_A)], color="#1b7837", s=110, zorder=5, edgecolor="black", label=f"State A: Healthy ($\\Pi={pi_A:.2f}$)")
ax1.scatter([pi_B], [abs(lam_B)], color="#d73027", s=110, zorder=5, edgecolor="black", label=f"State B: Exhausted ($\\Pi={pi_B:.2f}$)")

ax1.annotate("State B\n(Rigid Trapping)", xy=(pi_B, abs(lam_B)), xytext=(pi_B + 0.03, abs(lam_B) + 0.35),
             arrowprops=dict(arrowstyle="->", color="#d73027"), fontweight="bold", color="#d73027", fontsize=9)
ax1.annotate("State A\n(Adaptive)", xy=(pi_A, abs(lam_A)), xytext=(pi_A - 0.05, abs(lam_A) + 0.35),
             arrowprops=dict(arrowstyle="->", color="#1b7837"), fontweight="bold", color="#1b7837", fontsize=9)

ax1.set_xlabel("Plasticity ($\\Pi$) — Inverse Configurational Constraint")
ax1.set_ylabel("Local Dynamical Stability ($|\\lambda_{\\max}|$)")
ax1.set_title("(a) Degeneracy of Local Stability Across $\\Pi^*$")
ax1.set_xlim(0.0, 0.95)
ax1.set_ylim(0.0, 2.2)
ax1.legend(loc="upper right", frameon=True)
ax1.grid(True, linestyle="--", alpha=0.3)

# --- Panel B: State A Time-Series Trajectory ---
ax2 = fig.add_subplot(gs[0, 1])
ax2.axvspan(15.0, 22.0, color="orange", alpha=0.15, label="Environmental Demand Pulse")
ax2.plot(t, z_A[:, 0], color="#1b7837", linewidth=1.2, label="Vagal Tone ($z_1$)")
ax2.plot(t, z_A[:, 1], color="#762a83", linewidth=1.0, alpha=0.8, linestyle="--", label="Sympathetic Tone ($z_2$)")
ax2.set_ylabel("Normalized Activity")
ax2.set_title(f"(b) State A (Healthy): High Plasticity ($\\Pi={pi_A:.2f}$, $\\sigma_{{z_1}}={np.std(z_A[:,0]):.2f}$)")
ax2.set_ylim(-1.8, 1.8)
ax2.legend(loc="upper right", ncol=2, frameon=True)
ax2.grid(True, linestyle="--", alpha=0.3)

# --- Panel C: State B Time-Series Trajectory ---
ax3 = fig.add_subplot(gs[1, 1])
ax3.axvspan(15.0, 22.0, color="orange", alpha=0.15, label="Environmental Demand Pulse")
ax3.plot(t, z_B[:, 0], color="#d73027", linewidth=1.2, label="Vagal Tone ($z_1$)")
ax3.plot(t, z_B[:, 1], color="#762a83", linewidth=1.0, alpha=0.8, linestyle="--", label="Sympathetic Tone ($z_2$)")
ax3.set_xlabel("Time (Arbitrary Regulatory Units)")
ax3.set_ylabel("Normalized Activity")
ax3.set_title(f"(c) State B (Exhausted): Rigid Trapping ($\\Pi={pi_B:.2f}$, $\\sigma_{{z_1}}={np.std(z_B[:,0]):.2f}$)")
ax3.set_ylim(-1.8, 1.8)
ax3.legend(loc="upper right", ncol=2, frameon=True)
ax3.grid(True, linestyle="--", alpha=0.3)

plt.savefig("autonomic_network_simulation.pdf", bbox_inches="tight")
plt.savefig("autonomic_network_simulation.png", dpi=300, bbox_inches="tight")
print("Saved autonomic_network_simulation.pdf and .png successfully.")