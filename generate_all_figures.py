import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import null_space, pinv

# Global publication styling for LaTeX / arXiv consistency
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "legend.fontsize": 8.5,
    "figure.dpi": 300
})

# ==============================================================================
# PART 1: 4-STATE BIPARTITE MARKOV MODEL & THERMODYNAMICS (Horowitz & Esposito)
# ==============================================================================
# Joint states: 0=(x=0, y=0), 1=(x=1, y=0), 2=(x=0, y=1), 3=(x=1, y=1)
# x in {0,1}: Controller state (0 = Baseline/Vagal, 1 = Active/Compensatory)
# y in {0,1}: Plant state (0 = Homeostatic, 1 = Perturbed/Loaded)

def build_bipartite_rates(d, U, c=1.0, k_plant=1.0, k_ctrl=4.0, coupling=2.5):
    """
    Constructs transition rates for the 4-state bipartite Controller-Plant network
    (Equations 17-18 in main.tex).
    """
    g_fb = coupling * U * (c / (0.3 + c))
    
    # Plant transitions (x fixed): y=0 <-> y=1
    w_y10_x0 = k_plant * np.exp(0.6 * d)
    w_y01_x0 = k_plant * np.exp(-0.2 * d)
    w_y10_x1 = k_plant * np.exp(0.6 * d - g_fb)
    w_y01_x1 = k_plant * np.exp(-0.2 * d + g_fb)
    
    # Controller transitions (y fixed): x=0 <-> x=1
    rate_X = k_ctrl * U
    w_x10_y0 = rate_X * np.exp(-1.2)
    w_x01_y0 = rate_X * np.exp(+1.2)
    w_x10_y1 = rate_X * np.exp(+1.2)
    w_x01_y1 = rate_X * np.exp(-1.2)
    
    W = np.zeros((4, 4))
    W[1, 0], W[0, 1] = w_x10_y0, w_x01_y0
    W[3, 2], W[2, 3] = w_x10_y1, w_x01_y1
    W[2, 0], W[0, 2] = w_y10_x0, w_y01_x0
    W[3, 1], W[1, 3] = w_y10_x1, w_y01_x1
    
    for j in range(4):
        W[j, j] = -np.sum(W[:, j])
        
    return W

def solve_bipartite_thermodynamics(d, U, c=1.0):
    """
    Computes exact stationary distribution p(x,y), continuous information flow I_dot,
    Controller reservoir dissipation Sr_X, entropy production Si_X, and efficiency eps_X.
    """
    W = build_bipartite_rates(d, U, c)
    ns = null_space(W)
    p = np.abs(ns[:, 0])
    p /= np.sum(p)
    
    px = np.array([p[0] + p[2], p[1] + p[3]])
    py_given_x = np.array([
        [p[0] / px[0], p[1] / px[1]],
        [p[2] / px[0], p[3] / px[1]]
    ])
    
    J_x_y0 = W[1, 0] * p[0] - W[0, 1] * p[1]
    J_x_y1 = W[3, 2] * p[2] - W[2, 3] * p[3]
    
    I_dot = (
        J_x_y0 * np.log(py_given_x[0, 1] / py_given_x[0, 0]) +
        J_x_y1 * np.log(py_given_x[1, 1] / py_given_x[1, 0])
    )
    Sr_X = (
        J_x_y0 * np.log(W[1, 0] / W[0, 1]) +
        J_x_y1 * np.log(W[3, 2] / W[2, 3])
    )
    Si_X = max(Sr_X - I_dot, 1e-12)
    eps_X = np.clip(I_dot / Sr_X, 0.0, 1.0) if Sr_X > 1e-12 else 0.0
    
    return {"p": p, "I_dot": I_dot, "Sr_X": Sr_X, "Si_X": Si_X, "eps_X": eps_X}

def simulate_hysteresis_sweep(U_val, d_min=0.2, d_max=3.2, n_pts=120):
    """
    Sweeps demand d upward and downward to compute recovery hysteresis in slow reserve c_t.
    """
    d_up = np.linspace(d_min, d_max, n_pts)
    d_down = np.linspace(d_max, d_min, n_pts)
    
    def relax_c(d_val, c_init, steps=400, dt=0.05):
        c = c_init
        for _ in range(steps):
            res = solve_bipartite_thermodynamics(d_val, U_val, c)
            recovery = 0.42 * (1.0 - c) * (c**2 / (0.12 + c**2)) + 0.04
            drain = 0.28 * res["Si_X"] * (1.0 + 0.6 * d_val)
            c = np.clip(c + dt * (recovery - drain), 0.02, 1.0)
        return c

    c_up, c_curr = [], 0.92
    for d_val in d_up:
        c_curr = relax_c(d_val, c_curr)
        c_up.append(c_curr)
        
    c_down = []
    for d_val in d_down:
        c_curr = relax_c(d_val, c_curr)
        c_down.append(c_curr)
        
    return d_up, np.array(c_up), d_down, np.array(c_down)

def generate_bipartite_figure():
    print("Generating Figure 3: bipartite_markov_simulation.pdf ...")
    d_grid = np.linspace(0.2, 3.0, 40)
    U_grid = np.linspace(0.15, 1.0, 40)
    Si_map = np.zeros((len(U_grid), len(d_grid)))
    eps_map = np.zeros((len(U_grid), len(d_grid)))

    for i, U_val in enumerate(U_grid):
        for j, d_val in enumerate(d_grid):
            out = solve_bipartite_thermodynamics(d_val, U_val, c=0.85)
            Si_map[i, j] = out["Si_X"]
            eps_map[i, j] = out["eps_X"]

    d_up_hi, c_up_hi, d_dn_hi, c_dn_hi = simulate_hysteresis_sweep(U_val=1.0)
    d_up_lo, c_up_lo, d_dn_lo, c_dn_lo = simulate_hysteresis_sweep(U_val=0.25)

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
    plt.subplots_adjust(wspace=0.32)

    im1 = axes[0].imshow(Si_map, origin="lower", aspect="auto",
                         extent=[d_grid[0], d_grid[-1], U_grid[0], U_grid[-1]], cmap="magma")
    fig.colorbar(im1, ax=axes[0], fraction=0.046, pad=0.04).set_label("Controller Dissipation $\\dot{\\mathcal{S}}_i^X$")
    axes[0].set_xlabel("Environmental Demand ($d$)")
    axes[0].set_ylabel("Decision Latitude ($\\mathcal{U}$)")
    axes[0].set_title("(a) Coordination Dissipation $\\dot{\\mathcal{S}}_i^X$")

    im2 = axes[1].imshow(eps_map, origin="lower", aspect="auto",
                         extent=[d_grid[0], d_grid[-1], U_grid[0], U_grid[-1]], cmap="viridis", vmin=0, vmax=1)
    fig.colorbar(im2, ax=axes[1], fraction=0.046, pad=0.04).set_label("Informational Efficiency $\\varepsilon^X = \\dot{\\mathcal{I}} / \\dot{\\mathcal{S}}_r^X$")
    axes[1].set_xlabel("Environmental Demand ($d$)")
    axes[1].set_ylabel("Decision Latitude ($\\mathcal{U}$)")
    axes[1].set_title("(b) Informational Efficiency $\\varepsilon^X$")

    axes[2].plot(d_up_hi, c_up_hi, color="#1b7837", lw=2.0, label="High Control ($\\mathcal{U}=1.0$): Exposure")
    axes[2].plot(d_dn_hi, c_dn_hi, color="#1b7837", lw=1.5, ls="--", label="High Control ($\\mathcal{U}=1.0$): Recovery")
    axes[2].plot(d_up_lo, c_up_lo, color="#d73027", lw=2.0, label="Low Control ($\\mathcal{U}=0.25$): Exposure")
    axes[2].plot(d_dn_lo, c_dn_lo, color="#d73027", lw=1.5, ls="--", label="Low Control ($\\mathcal{U}=0.25$): Recovery")

    axes[2].annotate(
        "Hysteresis Trap\n(Persistent Depletion)",
        xy=(0.8, c_dn_lo[np.argmin(np.abs(d_dn_lo - 0.8))]),
        xytext=(1.15, 0.25),
        arrowprops=dict(arrowstyle="->", color="#d73027"),
        fontsize=8.5, fontweight="bold", color="#d73027"
    )
    axes[2].set_xlabel("Environmental Demand ($d$)")
    axes[2].set_ylabel("Slow Adaptive Reserve ($c_t$)")
    axes[2].set_title("(c) Recovery Hysteresis Under Low Control")
    axes[2].set_ylim(0.0, 1.05)
    axes[2].legend(loc="lower left", frameon=True, fontsize=7.8)
    axes[2].grid(True, linestyle="--", alpha=0.3)

    plt.savefig("bipartite_markov_simulation.pdf", bbox_inches="tight")
    plt.savefig("bipartite_markov_simulation.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

# ==============================================================================
# PART 2: THERMODYNAMIC UNCERTAINTY RELATION (Marsland, Cui, & Horowitz)
# ==============================================================================
def compute_tur_precision(d, U, c=0.85):
    """
    Computes exact steady-state entropy per cycle (Delta_S) and coherent cycles
    (N = T^2 / D) via Moore-Penrose pseudoinverse current fluctuation theory.
    """
    W = build_bipartite_rates(d, U, c)
    ns = null_space(W)
    p = np.abs(ns[:, 0])
    p /= np.sum(p)
    
    S_dot = 0.0
    for a in range(4):
        for b in range(4):
            if a != b and W[a, b] > 0 and W[b, a] > 0:
                S_dot += W[a, b] * p[b] * np.log((W[a, b] * p[b]) / (W[b, a] * p[a]))
                
    d_mat = np.zeros((4, 4))
    d_mat[2, 0] = +1.0
    d_mat[0, 2] = -1.0
    
    J_C = np.sum(d_mat * W * p[None, :])
    T_cycle = 1.0 / abs(J_C)
    Delta_S = S_dot * T_cycle
    
    W_pinv = pinv(W)
    A_link = np.sum((d_mat**2) * W * p[None, :])
    j_vec = np.sum(d_mat * W * p[None, :], axis=0)
    two_D_J = A_link - 2.0 * np.sum(j_vec * (W_pinv @ j_vec))
    N_coherent = abs(J_C) / two_D_J
    
    return Delta_S, N_coherent

def generate_tur_figure():
    print("Generating Figure 1: tur_precision_bound.pdf ...")
    d_vals = np.linspace(0.3, 4.5, 50)
    dS_hi, N_hi = zip(*[compute_tur_precision(d, U=1.0) for d in d_vals])
    dS_lo, N_lo = zip(*[compute_tur_precision(d, U=0.25) for d in d_vals])

    fig, ax = plt.subplots(figsize=(6.2, 4.3))
    dS_ref = np.linspace(0.1, max(max(dS_hi), max(dS_lo)) * 1.05, 200)
    ax.plot(dS_ref, 0.5 * dS_ref, "k--", lw=1.4, label="TUR Universal Bound ($\\mathcal{N} = \\Delta S / 2$)")
    ax.plot(dS_hi, N_hi, color="#1b7837", lw=2.2, label="High Decision Latitude ($\\mathcal{U} = 1.0$, $N_{\\mathrm{eff}} \\approx 4$)")
    ax.plot(dS_lo, N_lo, color="#d73027", lw=2.2, label="Low Decision Latitude ($\\mathcal{U} = 0.25$, $N_{\\mathrm{eff}}$ Collapsed)")

    ax.set_xlabel("Entropy Production per Regulatory Cycle ($\\Delta S$)")
    ax.set_ylabel("Coherent Regulatory Cycles ($\\mathcal{N} = T^2 / D$)")
    ax.set_title("TUR Precision Bound & $N_{\\mathrm{eff}}$ Saturation Under Constraint")
    ax.set_xlim(0, min(14, max(dS_hi)))
    ax.set_ylim(0, 4.5)
    ax.legend(loc="upper left", frameon=True)
    ax.grid(True, linestyle="--", alpha=0.3)

    plt.savefig("tur_precision_bound.pdf", bbox_inches="tight")
    plt.savefig("tur_precision_bound.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  -> Asymptotic N_eff (High Control): {max(N_hi):.2f} states | (Low Control): {max(N_lo):.2f} states")

# ==============================================================================
# PART 3: 2-NODE COUPLED AUTONOMIC NETWORK (Branchi Coordinates)
# ==============================================================================
def compute_coordinates(D1, D2, W11, W12, W21, W22, tau1=1.0, tau2=1.0):
    J = np.array([
        [(-D1 + W11) / tau1, W12 / tau1],
        [W21 / tau2, (-D2 + W22) / tau2]
    ])
Use code with caution.

eigvals = np.linalg.eigvals(J)
lambda_max = float(np.max(np.real(eigvals)))
delta_crit = float(np.linalg.det(J))
norm_sq = D12 + D22 + W112 + W122 + W212 + W222
pi = 1.0 / np.sqrt(norm_sq)
return pi, lambda_max, delta_crit
def simulate_autonomic_network(
D=1.0, w=0.8, tau1=1.0, tau2=1.0, sigma=0.15,
dt=0.01, T=45.0, pulse_start=15.0, pulse_end=22.0,
pulse_amp=1.5, seed=42
):
rng = np.random.default_rng(seed)
steps = int(T / dt)
t = np.linspace(0, T, steps)
z = np.zeros((steps, 2))
dW = rng.normal(0.0, np.sqrt(dt), size=(steps - 1, 2))
for k in range(steps - 1):
h1, h2 = (-pulse_amp, +pulse_amp) if (pulse_start <= t[k] <= pulse_end) else (0.0, 0.0)
dz1 = (-D * z[k, 0] - w * np.tanh(z[k, 1]) + h1) * (dt / tau1) + (sigma / tau1) * dW[k, 0]
dz2 = (-D * z[k, 1] - w * np.tanh(z[k, 0]) + h2) * (dt / tau2) + (sigma / tau2) * dW[k, 1]
z[k + 1, 0] = z[k, 0] + dz1
z[k + 1, 1] = z[k, 1] + dz2
return t, z
def generate_autonomic_figure():
print("Generating Figure 2: autonomic_network_simulation.pdf ...")
D_vals = np.linspace(0.4, 6.0, 60)
w_vals = np.linspace(0.1, 5.8, 60)
Pi_grid, Stab_grid = [], []
for D_i in D_vals:
for w_j in w_vals:
if w_j < D_i:
pi_val, lam_val, _ = compute_coordinates(D_i, D_i, 0.0, -w_j, -w_j, 0.0)
Pi_grid.append(pi_val)
Stab_grid.append(abs(lam_val))
pi_A, lam_A, _ = compute_coordinates(1.0, 1.0, 0.0, -0.8, -0.8, 0.0)
pi_B, lam_B, _ = compute_coordinates(5.0, 5.0, 0.0, -4.8, -4.8, 0.0)
t, z_A = simulate_autonomic_network(D=1.0, w=0.8, seed=42)
_, z_B = simulate_autonomic_network(D=5.0, w=4.8, seed=42)
fig = plt.figure(figsize=(11, 6.5))
gs = fig.add_gridspec(2, 2, width_ratios=[1.05, 1.2], hspace=0.35, wspace=0.28)
ax1 = fig.add_subplot(gs[:, 0])
ax1.scatter(Pi_grid, Stab_grid, c="lightgray", s=10, alpha=0.5, label="Accessible $(D, w)$ Parameter Space")
ax1.axhline(abs(lam_A), color="black", linestyle=":", linewidth=1.2, label=f"Iso-Stability Line ($|\lambda_{{\max}}| = {abs(lam_A):.2f}$)")
ax1.axvline(0.50, color="navy", linestyle="--", linewidth=1.2, label="Optimal Plasticity Threshold ($\Pi^*$)")
ax1.scatter([pi_A], [abs(lam_A)], color="#1b7837", s=110, zorder=5, edgecolor="black", label=f"State A: Healthy ($\Pi={pi_A:.2f}$)")
ax1.scatter([pi_B], [abs(lam_B)], color="#d73027", s=110, zorder=5, edgecolor="black", label=f"State B: Exhausted ($\Pi={pi_B:.2f}$)")
ax1.annotate("State B\n(Rigid Trapping)", xy=(pi_B, abs(lam_B)), xytext=(pi_B + 0.03, abs(lam_B) + 0.35),
arrowprops=dict(arrowstyle="->", color="#d73027"), fontweight="bold", color="#d73027", fontsize=9)
ax1.annotate("State A\n(Adaptive)", xy=(pi_A, abs(lam_A)), xytext=(pi_A - 0.05, abs(lam_A) + 0.35),
arrowprops=dict(arrowstyle="->", color="#1b7837"), fontweight="bold", color="#1b7837", fontsize=9)
ax1.set_xlabel("Plasticity ($\Pi$) — Inverse Configurational Constraint")
ax1.set_ylabel("Local Dynamical Stability ($|\lambda_{\max}|$)")
ax1.set_title("(a) Degeneracy of Local Stability Across $\Pi^*$")
ax1.set_xlim(0.0, 0.95)
ax1.set_ylim(0.0, 2.2)
ax1.legend(loc="upper right", frameon=True)
ax1.grid(True, linestyle="--", alpha=0.3)
ax2 = fig.add_subplot(gs[0, 1])
ax2.axvspan(15.0, 22.0, color="orange", alpha=0.15, label="Environmental Demand Pulse")
ax2.plot(t, z_A[:, 0], color="#1b7837", linewidth=1.2, label="Vagal Tone ($z_1$)")
ax2.plot(t, z_A[:, 1], color="#762a83", linewidth=1.0, alpha=0.8, linestyle="--", label="Sympathetic Tone ($z_2$)")
ax2.set_ylabel("Normalized Activity")
ax2.set_title(f"(b) State A (Healthy): High Plasticity ($\Pi={pi_A:.2f}$, $\sigma_{{z_1}}={np.std(z_A[:,0]):.2f}$)")
ax2.set_ylim(-1.8, 1.8)
ax2.legend(loc="upper right", ncol=2, frameon=True)
ax2.grid(True, linestyle="--", alpha=0.3)
ax3 = fig.add_subplot(gs[1, 1])
ax3.axvspan(15.0, 22.0, color="orange", alpha=0.15, label="Environmental Demand Pulse")
ax3.plot(t, z_B[:, 0], color="#d73027", linewidth=1.2, label="Vagal Tone ($z_1$)")
ax3.plot(t, z_B[:, 1], color="#762a83", linewidth=1.0, alpha=0.8, linestyle="--", label="Sympathetic Tone ($z_2$)")
ax3.set_xlabel("Time (Arbitrary Regulatory Units)")
ax3.set_ylabel("Normalized Activity")
ax3.set_title(f"(c) State B (Exhausted): Rigid Trapping ($\Pi={pi_B:.2f}$, $\sigma_{{z_1}}={np.std(z_B[:,0]):.2f}$)")
ax3.set_ylim(-1.8, 1.8)
ax3.legend(loc="upper right", ncol=2, frameon=True)
ax3.grid(True, linestyle="--", alpha=0.3)
plt.savefig("autonomic_network_simulation.pdf", bbox_inches="tight")
plt.savefig("autonomic_network_simulation.png", dpi=300, bbox_inches="tight")
plt.close(fig)
print(f" -> State A Vagal SD: {np.std(z_A[:,0]):.4f} | State B Vagal SD: {np.std(z_B[:,0]):.4f}")

==============================================================================

MAIN EXECUTION

==============================================================================
if name == "main":
generate_tur_figure()
generate_autonomic_figure()
generate_bipartite_figure()
print("\nAll three figures generated successfully and ready for Overleaf upload.")