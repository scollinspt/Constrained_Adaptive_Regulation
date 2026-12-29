from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


FIGURE_DIR = Path(__file__).resolve().parent / "draft" / "figures"


def compute_coordinates(D1, D2, W11, W12, W21, W22, tau1=1.0, tau2=1.0):
    """Compute plasticity, leading stability eigenvalue, and criticality."""
    jacobian = np.array(
        [
            [(-D1 + W11) / tau1, W12 / tau1],
            [W21 / tau2, (-D2 + W22) / tau2],
        ]
    )
    eigenvalues = np.linalg.eigvals(jacobian)
    lambda_max = float(np.max(np.real(eigenvalues)))
    delta_crit = float(np.linalg.det(jacobian))
    norm_squared = D1**2 + D2**2 + W11**2 + W12**2 + W21**2 + W22**2
    return 1.0 / np.sqrt(norm_squared), lambda_max, delta_crit


def simulate_autonomic_network(
    D=1.0,
    w=0.8,
    tau1=1.0,
    tau2=1.0,
    sigma=0.15,
    dt=0.01,
    duration=45.0,
    pulse_start=15.0,
    pulse_end=22.0,
    pulse_amp=1.5,
    seed=42,
):
    """Integrate the coupled vagal-sympathetic SDE with Euler-Maruyama."""
    rng = np.random.default_rng(seed)
    steps = int(duration / dt)
    time = np.linspace(0.0, duration, steps)
    state = np.zeros((steps, 2))
    d_w = rng.normal(0.0, np.sqrt(dt), size=(steps - 1, 2))

    for k in range(steps - 1):
        if pulse_start <= time[k] <= pulse_end:
            h1, h2 = -pulse_amp, pulse_amp
        else:
            h1, h2 = 0.0, 0.0

        dz1 = (
            (-D * state[k, 0] - w * np.tanh(state[k, 1]) + h1) * (dt / tau1)
            + (sigma / tau1) * d_w[k, 0]
        )
        dz2 = (
            (-D * state[k, 1] - w * np.tanh(state[k, 0]) + h2) * (dt / tau2)
            + (sigma / tau2) * d_w[k, 1]
        )
        state[k + 1] = state[k] + np.array([dz1, dz2])

    return time, state


def generate_autonomic_figure(output_dir=FIGURE_DIR):
    """Generate the plasticity-stability and matched-trajectory figure."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    D_values = np.linspace(0.4, 6.0, 60)
    w_values = np.linspace(0.1, 5.8, 60)
    plasticity_grid = []
    stability_grid = []
    for D_value in D_values:
        for w_value in w_values:
            if w_value < D_value:
                plasticity, stability, _ = compute_coordinates(
                    D_value, D_value, 0.0, -w_value, -w_value, 0.0
                )
                plasticity_grid.append(plasticity)
                stability_grid.append(abs(stability))

    pi_a, lambda_a, _ = compute_coordinates(
        1.0, 1.0, 0.0, -0.8, -0.8, 0.0
    )
    pi_b, lambda_b, _ = compute_coordinates(
        5.0, 5.0, 0.0, -4.8, -4.8, 0.0
    )
    time, state_a = simulate_autonomic_network(D=1.0, w=0.8, seed=42)
    _, state_b = simulate_autonomic_network(D=5.0, w=4.8, seed=42)

    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.size": 10,
            "axes.labelsize": 10,
            "axes.titlesize": 11,
            "legend.fontsize": 8.5,
            "figure.dpi": 300,
        }
    )
    fig = plt.figure(figsize=(11, 6.5))
    grid = fig.add_gridspec(
        2, 2, width_ratios=[1.05, 1.2], hspace=0.35, wspace=0.28
    )

    ax1 = fig.add_subplot(grid[:, 0])
    ax1.scatter(
        plasticity_grid,
        stability_grid,
        c="lightgray",
        s=10,
        alpha=0.5,
        label="Stable $(D, w)$ parameter space",
    )
    ax1.axhline(
        abs(lambda_a),
        color="black",
        linestyle=":",
        linewidth=1.2,
        label=rf"Iso-stability line ($|\lambda_{{\max}}| = {abs(lambda_a):.2f}$)",
    )
    ax1.axvline(
        0.50,
        color="navy",
        linestyle="--",
        linewidth=1.2,
        label=r"Illustrative optimal-plasticity threshold ($\Pi^*$)",
    )
    ax1.scatter(
        [pi_a],
        [abs(lambda_a)],
        color="#1b7837",
        s=110,
        zorder=5,
        edgecolor="black",
        label=rf"State A ($\Pi={pi_a:.2f}$)",
    )
    ax1.scatter(
        [pi_b],
        [abs(lambda_b)],
        color="#d73027",
        s=110,
        zorder=5,
        edgecolor="black",
        label=rf"State B ($\Pi={pi_b:.2f}$)",
    )
    ax1.annotate(
        "State B\n(Rigid)",
        xy=(pi_b, abs(lambda_b)),
        xytext=(pi_b + 0.03, abs(lambda_b) + 0.35),
        arrowprops=dict(arrowstyle="->", color="#d73027"),
        fontweight="bold",
        color="#d73027",
        fontsize=9,
    )
    ax1.annotate(
        "State A\n(Adaptive)",
        xy=(pi_a, abs(lambda_a)),
        xytext=(pi_a - 0.05, abs(lambda_a) + 0.35),
        arrowprops=dict(arrowstyle="->", color="#1b7837"),
        fontweight="bold",
        color="#1b7837",
        fontsize=9,
    )
    ax1.set_xlabel(r"Plasticity ($\Pi$)")
    ax1.set_ylabel(r"Local dynamical stability ($|\lambda_{\max}|$)")
    ax1.set_title(r"(a) Local-stability degeneracy across $\Pi$")
    ax1.set_xlim(0.0, 0.95)
    ax1.set_ylim(0.0, 2.2)
    ax1.legend(loc="upper right", frameon=True)
    ax1.grid(True, linestyle="--", alpha=0.3)

    ax2 = fig.add_subplot(grid[0, 1])
    ax2.axvspan(15.0, 22.0, color="orange", alpha=0.15, label="Demand pulse")
    ax2.plot(time, state_a[:, 0], color="#1b7837", lw=1.2, label=r"Vagal ($z_1$)")
    ax2.plot(
        time,
        state_a[:, 1],
        color="#762a83",
        lw=1.0,
        alpha=0.8,
        ls="--",
        label=r"Sympathetic ($z_2$)",
    )
    ax2.set_ylabel("Normalized activity")
    ax2.set_title(
        rf"(b) State A: $\Pi={pi_a:.2f}$, "
        rf"$\sigma_{{z_1}}={np.std(state_a[:, 0]):.2f}$"
    )
    ax2.set_ylim(-1.8, 1.8)
    ax2.legend(loc="upper right", ncol=2, frameon=True)
    ax2.grid(True, linestyle="--", alpha=0.3)

    ax3 = fig.add_subplot(grid[1, 1])
    ax3.axvspan(15.0, 22.0, color="orange", alpha=0.15, label="Demand pulse")
    ax3.plot(time, state_b[:, 0], color="#d73027", lw=1.2, label=r"Vagal ($z_1$)")
    ax3.plot(
        time,
        state_b[:, 1],
        color="#762a83",
        lw=1.0,
        alpha=0.8,
        ls="--",
        label=r"Sympathetic ($z_2$)",
    )
    ax3.set_xlabel("Time (arbitrary regulatory units)")
    ax3.set_ylabel("Normalized activity")
    ax3.set_title(
        rf"(c) State B: $\Pi={pi_b:.2f}$, "
        rf"$\sigma_{{z_1}}={np.std(state_b[:, 0]):.2f}$"
    )
    ax3.set_ylim(-1.8, 1.8)
    ax3.legend(loc="upper right", ncol=2, frameon=True)
    ax3.grid(True, linestyle="--", alpha=0.3)

    stem = "autonomic_network_simulation"
    fig.savefig(output_dir / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(output_dir / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    metrics = {
        "state_a_sd": float(np.std(state_a[:, 0])),
        "state_b_sd": float(np.std(state_b[:, 0])),
        "pi_a": pi_a,
        "pi_b": pi_b,
        "lambda_a": lambda_a,
        "lambda_b": lambda_b,
    }
    print(
        f"Saved {output_dir / stem}.pdf and .png; "
        f"vagal SDs: {metrics['state_a_sd']:.4f} / {metrics['state_b_sd']:.4f}."
    )
    return metrics


if __name__ == "__main__":
    generate_autonomic_figure()
