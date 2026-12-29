import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import null_space, pinv

def build_bipartite_rates(d, U, c=1.0, k_plant=1.0, k_ctrl=4.0, coupling=2.5):
    g_fb = coupling * U * (c / (0.3 + c))
    w_y10_x0 = k_plant * np.exp(0.6 * d)
    w_y01_x0 = k_plant * np.exp(-0.2 * d)
    w_y10_x1 = k_plant * np.exp(0.6 * d - g_fb)
    w_y01_x1 = k_plant * np.exp(-0.2 * d + g_fb)
    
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

def compute_tur_precision(d, U, c=0.85):
    """
    Computes exact steady-state entropy per cycle (Delta_S) and number of
    coherent regulatory cycles (N = T^2 / D) using exact Markov current
    fluctuation theory (Gingrich et al. 2016 / Marsland et al. 2019).
    """
    W = build_bipartite_rates(d, U, c)
    ns = null_space(W)
    p = np.abs(ns[:, 0])
    p /= np.sum(p)
    
    # Total steady-state entropy production rate S_dot (k_B = 1)
    S_dot = 0.0
    for a in range(4):
        for b in range(4):
            if a != b and W[a, b] > 0 and W[b, a] > 0:
                S_dot += W[a, b] * p[b] * np.log((W[a, b] * p[b]) / (W[b, a] * p[a]))
                
    # Net global cycle current J_C measured across transition (0,0) <-> (0,1)
    # Indicator matrix d_mat[a, b] = +1 for (0,0)->(0,1), -1 for (0,1)->(0,0)
    d_mat = np.zeros((4, 4))
    d_mat[2, 0] = +1.0
    d_mat[0, 2] = -1.0
    
    J_C = np.sum(d_mat * W * p[None, :])
    T_cycle = 1.0 / abs(J_C)
    Delta_S = S_dot * T_cycle
    
    # Exact asymptotic current diffusivity D_J via pseudoinverse of W
    # Var(J_t) / t = 2 * D_J  =>  Var(tau_n) / n = D = (2 * D_J) / J_C^3
    # Coherent cycles N = T_cycle^2 / D = J_C / (2 * D_J)
    W_pinv = pinv(W)
    # Dynamical activity along the counted link
    A_link = np.sum((d_mat**2) * W * p[None, :])
    # Current vector per state
    j_vec = np.sum(d_mat * W * p[None, :], axis=0)
    
    two_D_J = A_link - 2.0 * np.sum(j_vec * (W_pinv @ j_vec))
    N_coherent = abs(J_C) / two_D_J
    
    return Delta_S, N_coherent

# ==============================================================================
# Sweep Demand (d) under High Control (U=1.0) vs. Low Control (U=0.25)
# ==============================================================================
d_vals = np.linspace(0.3, 4.5, 50)
dS_hi, N_hi = zip(*[compute_tur_precision(d, U=1.0) for d in d_vals])
dS_lo, N_lo = zip(*[compute_tur_precision(d, U=0.25) for d in d_vals])

plt.rcParams.update({"font.family": "serif", "font.size": 10, "figure.dpi": 300})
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
print(f"Asymptotic N_eff (High Control): {max(N_hi):.2f} states")
print(f"Asymptotic N_eff (Low Control):  {max(N_lo):.2f} states")