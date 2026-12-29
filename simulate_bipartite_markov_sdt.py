import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import null_space

# ==============================================================================
# 1. Exact 4-State Bipartite Markov Solver (Horowitz & Esposito, 2014)
# ==============================================================================
# Joint states: 0=(x=0, y=0), 1=(x=1, y=0), 2=(x=0, y=1), 3=(x=1, y=1)
# x in {0,1}: Controller state (0 = Baseline/Vagal, 1 = Active/Compensatory)
# y in {0,1}: Plant state (0 = Homeostatic, 1 = Perturbed/Loaded)

def build_bipartite_rates(d, U, c=1.0, k_plant=1.0, k_ctrl=4.0, coupling=2.5):
    """
    Constructs transition rates for the 4-state bipartite Controller-Plant network.
    - d: Environmental demand (drives Plant excitation y: 0 -> 1)
    - U: Decision latitude / action freedom in (0, 1] (scales Controller switching)
    - c: Slow adaptive capacity / reserve (supports effective feedback gain)
    """
    # Effective feedback gain depends on both external latitude U and internal reserve c
    g_fb = coupling * U * (c / (0.3 + c))
    
    # Plant transitions (x fixed): y=0 <-> y=1
    # When x=0 (uncompensated), demand d pushes y -> 1 strongly.
    # When x=1 (controller engaged), feedback suppresses y=1 and accelerates recovery y: 1 -> 0.
    w_y10_x0 = k_plant * np.exp(0.6 * d)          # (0,0) -> (0,1)
    w_y01_x0 = k_plant * np.exp(-0.2 * d)         # (0,1) -> (0,0)
    
    w_y10_x1 = k_plant * np.exp(0.6 * d - g_fb)   # (1,0) -> (1,1)
    w_y01_x1 = k_plant * np.exp(-0.2 * d + g_fb)  # (1,1) -> (1,0)
    
    # Controller transitions (y fixed): x=0 <-> x=1
    # Controller senses Plant state y and switches rate scaled by decision latitude U
    rate_X = k_ctrl * U
    w_x10_y0 = rate_X * np.exp(-1.2)              # (0,0) -> (1,0)
    w_x01_y0 = rate_X * np.exp(+1.2)              # (1,0) -> (0,0)
    
    w_x10_y1 = rate_X * np.exp(+1.2)              # (0,1) -> (1,1)
    w_x01_y1 = rate_X * np.exp(-1.2)              # (1,1) -> (0,1)
    
    # Assemble 4x4 rate matrix W (columns sum to 0, dp/dt = W @ p)
    W = np.zeros((4, 4))
    # Transitions along X (horizontal links)
    W[1, 0], W[0, 1] = w_x10_y0, w_x01_y0
    W[3, 2], W[2, 3] = w_x10_y1, w_x01_y1
    # Transitions along Y (vertical links)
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
    p /= np.sum(p)  # p = [p(0,0), p(1,0), p(0,1), p(1,1)]
    
    # Marginals
    px = np.array([p[0] + p[2], p[1] + p[3]])
    py = np.array([p[0] + p[1], p[2] + p[3]])
    
    # Conditional probabilities p(y|x) = p(x,y) / p(x)
    py_given_x = np.array([
        [p[0] / px[0], p[1] / px[1]],  # y=0 | x=0,1
        [p[2] / px[0], p[3] / px[1]]   # y=1 | x=0,1
    ])
    
    # Directed X currents (x'=0 -> x=1) for y=0 and y=1
    J_x_y0 = W[1, 0] * p[0] - W[0, 1] * p[1]
    J_x_y1 = W[3, 2] * p[2] - W[2, 3] * p[3]
    
    # Continuous Information Flow I_dot = I_dot^X (Eq. 10 & 17)
    I_dot = (
        J_x_y0 * np.log(py_given_x[0, 1] / py_given_x[0, 0]) +
        J_x_y1 * np.log(py_given_x[1, 1] / py_given_x[1, 0])
    )
    
    # Controller Reservoir Entropy Flow Sr^X (Eq. 6 restricted to X transitions)
    Sr_X = (
        J_x_y0 * np.log(W[1, 0] / W[0, 1]) +
        J_x_y1 * np.log(W[3, 2] / W[2, 3])
    )
    
    # Irreversible Entropy Production in Controller Si^X = Sr^X - I_dot >= 0 (Eq. 17)
    Si_X = max(Sr_X - I_dot, 1e-12)
    
    # Informational Efficiency eps^X = I_dot / Sr^X <= 1 (Eq. 18)
    eps_X = np.clip(I_dot / Sr_X, 0.0, 1.0) if Sr_X > 1e-12 else 0.0
    
    # Plant homeostatic stability (probability of remaining in unperturbed state y=0)
    plant_stability = py[0]
    
    return {
        "p": p, "I_dot": I_dot, "Sr_X": Sr_X,
        "Si_X": Si_X, "eps_X": eps_X, "plant_stability": plant_stability
    }

# ==============================================================================
# 2. Slow Reserve Hysteresis Sweep (Section 2.1 & Section 4.4)
# ==============================================================================
def simulate_hysteresis_sweep(U_val, d_min=0.2, d_max=3.2, n_pts=120):
    """
    Sweeps environmental demand d upward (strain exposure) and downward (restoration)
    to test for bistability and recovery hysteresis in slow adaptive reserve c_t.
    """
    d_up = np.linspace(d_min, d_max, n_pts)
    d_down = np.linspace(d_max, d_min, n_pts)
    
    def relax_c(d_val, c_init, steps=400, dt=0.05):
        c = c_init
        for _ in range(steps):
            res = solve_bipartite_thermodynamics(d_val, U_val, c)
            # Slow evolution: recovery/anabolic replenishment vs. coordination dissipation drain
            # Nonlinear cooperative stabilization threshold around c ~ 0.45
            recovery = 0.42 * (1.0 - c) * (c**2 / (0.12 + c**2)) + 0.04
            drain = 0.28 * res["Si_X"] * (1.0 + 0.6 * d_val)
            dc = recovery - drain
            c = np.clip(c + dt * dc, 0.02, 1.0)
        return c

    c_up = []
    c_curr = 0.92
    for d_val in d_up:
        c_curr = relax_c(d_val, c_curr)
        c_up.append(c_curr)
        
    c_down = []
    for d_val in d_down:
        c_curr = relax_c(d_val, c_curr)
        c_down.append(c_curr)
        
    return d_up, np.array(c_up), d_down, np.array(c_down)

# ==============================================================================
# 3. Run Simulations & Generate Publication Figure
# ==============================================================================
d_grid = np.linspace(0.2, 3.0, 40)
U_grid = np.linspace(0.15, 1.0, 40)

Si_map = np.zeros((len(U_grid), len(d_grid)))
eps_map = np.zeros((len(U_grid), len(d_grid)))

for i, U_val in enumerate(U_grid):
    for j, d_val in enumerate(d_grid):
        out = solve_bipartite_thermodynamics(d_val, U_val, c=0.85)
        Si_map[i, j] = out["Si_X"]
        eps_map[i, j] = out["eps_X"]

# Run hysteresis sweeps for High Control (U=1.0) vs Low Control (U=0.25)
d_up_hi, c_up_hi, d_dn_hi, c_dn_hi = simulate_hysteresis_sweep(U_val=1.0)
d_up_lo, c_up_lo, d_dn_lo, c_dn_lo = simulate_hysteresis_sweep(U_val=0.25)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "legend.fontsize": 8.5,
    "figure.dpi": 300
})

fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
plt.subplots_adjust(wspace=0.32)

# --- Panel A: Controller Entropy Production Heatmap ---
im1 = axes[0].imshow(
    Si_map, origin="lower", aspect="auto",
    extent=[d_grid[0], d_grid[-1], U_grid[0], U_grid[-1]],
    cmap="magma"
)
cbar1 = fig.colorbar(im1, ax=axes[0], fraction=0.046, pad=0.04)
cbar1.set_label("Controller Dissipation $\\dot{\\mathcal{S}}_i^X$")
axes[0].set_xlabel("Environmental Demand ($d$)")
axes[0].set_ylabel("Decision Latitude ($\\mathcal{U}$)")
axes[0].set_title("(a) Coordination Dissipation $\\dot{\\mathcal{S}}_i^X$")

# --- Panel B: Informational Efficiency Heatmap ---
im2 = axes[1].imshow(
    eps_map, origin="lower", aspect="auto",
    extent=[d_grid[0], d_grid[-1], U_grid[0], U_grid[-1]],
    cmap="viridis", vmin=0, vmax=1
)
cbar2 = fig.colorbar(im2, ax=axes[1], fraction=0.046, pad=0.04)
cbar2.set_label("Informational Efficiency $\\varepsilon^X = \\dot{\\mathcal{I}} / \\dot{\\mathcal{S}}_r^X$")
axes[1].set_xlabel("Environmental Demand ($d$)")
axes[1].set_ylabel("Decision Latitude ($\\mathcal{U}$)")
axes[1].set_title("(b) Informational Efficiency $\\varepsilon^X$")

# --- Panel C: Hysteresis Loop in Slow Adaptive Reserve c_t ---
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
print("Saved bipartite_markov_simulation.pdf and .png successfully.")