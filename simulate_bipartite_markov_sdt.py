from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import null_space


FIGURE_DIR = Path(__file__).resolve().parent / "draft" / "figures"


def build_bipartite_rates(d, U, c=1.0, k_plant=1.0, k_ctrl=4.0, coupling=2.5):
    """Construct the four-state Controller-Plant transition matrix."""
    feedback_gain = coupling * U * (c / (0.3 + c))
    plant_10_x0 = k_plant * np.exp(0.6 * d)
    plant_01_x0 = k_plant * np.exp(-0.2 * d)
    plant_10_x1 = k_plant * np.exp(0.6 * d - feedback_gain)
    plant_01_x1 = k_plant * np.exp(-0.2 * d + feedback_gain)

    controller_rate = k_ctrl * U
    controller_10_y0 = controller_rate * np.exp(-1.2)
    controller_01_y0 = controller_rate * np.exp(1.2)
    controller_10_y1 = controller_rate * np.exp(1.2)
    controller_01_y1 = controller_rate * np.exp(-1.2)

    matrix = np.zeros((4, 4))
    matrix[1, 0], matrix[0, 1] = controller_10_y0, controller_01_y0
    matrix[3, 2], matrix[2, 3] = controller_10_y1, controller_01_y1
    matrix[2, 0], matrix[0, 2] = plant_10_x0, plant_01_x0
    matrix[3, 1], matrix[1, 3] = plant_10_x1, plant_01_x1
    for column in range(4):
        matrix[column, column] = -np.sum(matrix[:, column])
    return matrix


def solve_bipartite_thermodynamics(d, U, c=1.0):
    """Compute the stationary distribution and Controller thermodynamics."""
    matrix = build_bipartite_rates(d, U, c)
    stationary = np.abs(null_space(matrix)[:, 0])
    stationary /= np.sum(stationary)

    p_x = np.array(
        [stationary[0] + stationary[2], stationary[1] + stationary[3]]
    )
    p_y = np.array(
        [stationary[0] + stationary[1], stationary[2] + stationary[3]]
    )
    p_y_given_x = np.array(
        [
            [stationary[0] / p_x[0], stationary[1] / p_x[1]],
            [stationary[2] / p_x[0], stationary[3] / p_x[1]],
        ]
    )
    current_x_y0 = matrix[1, 0] * stationary[0] - matrix[0, 1] * stationary[1]
    current_x_y1 = matrix[3, 2] * stationary[2] - matrix[2, 3] * stationary[3]

    information_flow = (
        current_x_y0
        * np.log(p_y_given_x[0, 1] / p_y_given_x[0, 0])
        + current_x_y1
        * np.log(p_y_given_x[1, 1] / p_y_given_x[1, 0])
    )
    reservoir_entropy = (
        current_x_y0 * np.log(matrix[1, 0] / matrix[0, 1])
        + current_x_y1 * np.log(matrix[3, 2] / matrix[2, 3])
    )
    irreversible_entropy = max(reservoir_entropy - information_flow, 1e-12)
    efficiency = (
        np.clip(information_flow / reservoir_entropy, 0.0, 1.0)
        if reservoir_entropy > 1e-12
        else 0.0
    )
    return {
        "p": stationary,
        "I_dot": information_flow,
        "Sr_X": reservoir_entropy,
        "Si_X": irreversible_entropy,
        "eps_X": efficiency,
        "plant_stability": p_y[0],
    }


def simulate_hysteresis_sweep(U_val, d_min=0.2, d_max=3.2, n_pts=120):
    """Sweep demand upward and downward to test slow-reserve hysteresis."""
    demand_up = np.linspace(d_min, d_max, n_pts)
    demand_down = np.linspace(d_max, d_min, n_pts)

    def relax_capacity(demand, initial, steps=400, dt=0.05):
        capacity = initial
        for _ in range(steps):
            result = solve_bipartite_thermodynamics(demand, U_val, capacity)
            recovery = (
                0.42
                * (1.0 - capacity)
                * (capacity**2 / (0.12 + capacity**2))
                + 0.04
            )
            drain = 0.28 * result["Si_X"] * (1.0 + 0.6 * demand)
            capacity = np.clip(
                capacity + dt * (recovery - drain), 0.02, 1.0
            )
        return capacity

    capacity_up = []
    current_capacity = 0.92
    for demand in demand_up:
        current_capacity = relax_capacity(demand, current_capacity)
        capacity_up.append(current_capacity)

    capacity_down = []
    for demand in demand_down:
        current_capacity = relax_capacity(demand, current_capacity)
        capacity_down.append(current_capacity)

    return (
        demand_up,
        np.asarray(capacity_up),
        demand_down,
        np.asarray(capacity_down),
    )


def generate_bipartite_figure(output_dir=FIGURE_DIR):
    """Generate thermodynamic heat maps and reserve-hysteresis trajectories."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    demand_grid = np.linspace(0.2, 3.0, 40)
    latitude_grid = np.linspace(0.15, 1.0, 40)
    entropy_map = np.zeros((len(latitude_grid), len(demand_grid)))
    efficiency_map = np.zeros_like(entropy_map)

    for latitude_index, latitude in enumerate(latitude_grid):
        for demand_index, demand in enumerate(demand_grid):
            result = solve_bipartite_thermodynamics(demand, latitude, c=0.85)
            entropy_map[latitude_index, demand_index] = result["Si_X"]
            efficiency_map[latitude_index, demand_index] = result["eps_X"]

    demand_up_high, capacity_up_high, demand_down_high, capacity_down_high = (
        simulate_hysteresis_sweep(U_val=1.0)
    )
    demand_up_low, capacity_up_low, demand_down_low, capacity_down_low = (
        simulate_hysteresis_sweep(U_val=0.25)
    )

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
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
    plt.subplots_adjust(wspace=0.32)

    entropy_image = axes[0].imshow(
        entropy_map,
        origin="lower",
        aspect="auto",
        extent=[
            demand_grid[0],
            demand_grid[-1],
            latitude_grid[0],
            latitude_grid[-1],
        ],
        cmap="magma",
    )
    entropy_bar = fig.colorbar(
        entropy_image, ax=axes[0], fraction=0.046, pad=0.04
    )
    entropy_bar.set_label(r"Controller dissipation $\dot{\mathcal{S}}_i^X$")
    axes[0].set_xlabel(r"Environmental demand ($d$)")
    axes[0].set_ylabel(r"Decision latitude ($\mathcal{U}$)")
    axes[0].set_title(r"(a) Coordination dissipation $\dot{\mathcal{S}}_i^X$")

    efficiency_image = axes[1].imshow(
        efficiency_map,
        origin="lower",
        aspect="auto",
        extent=[
            demand_grid[0],
            demand_grid[-1],
            latitude_grid[0],
            latitude_grid[-1],
        ],
        cmap="viridis",
        vmin=0,
        vmax=1,
    )
    efficiency_bar = fig.colorbar(
        efficiency_image, ax=axes[1], fraction=0.046, pad=0.04
    )
    efficiency_bar.set_label(r"Informational efficiency $\varepsilon^X$")
    axes[1].set_xlabel(r"Environmental demand ($d$)")
    axes[1].set_ylabel(r"Decision latitude ($\mathcal{U}$)")
    axes[1].set_title(r"(b) Informational efficiency $\varepsilon^X$")

    axes[2].plot(
        demand_up_high,
        capacity_up_high,
        color="#1b7837",
        lw=2.0,
        label=r"High control: exposure",
    )
    axes[2].plot(
        demand_down_high,
        capacity_down_high,
        color="#1b7837",
        lw=1.5,
        ls="--",
        label=r"High control: recovery",
    )
    axes[2].plot(
        demand_up_low,
        capacity_up_low,
        color="#d73027",
        lw=2.0,
        label=r"Low control: exposure",
    )
    axes[2].plot(
        demand_down_low,
        capacity_down_low,
        color="#d73027",
        lw=1.5,
        ls="--",
        label=r"Low control: recovery",
    )
    axes[2].annotate(
        "Persistent depletion",
        xy=(
            0.8,
            capacity_down_low[np.argmin(np.abs(demand_down_low - 0.8))],
        ),
        xytext=(1.15, 0.25),
        arrowprops=dict(arrowstyle="->", color="#d73027"),
        fontsize=8.5,
        fontweight="bold",
        color="#d73027",
    )
    axes[2].set_xlabel(r"Environmental demand ($d$)")
    axes[2].set_ylabel(r"Slow adaptive reserve ($c_t$)")
    axes[2].set_title("(c) Recovery under low and high control")
    axes[2].set_ylim(0.0, 1.05)
    axes[2].legend(loc="lower left", frameon=True, fontsize=7.8)
    axes[2].grid(True, linestyle="--", alpha=0.3)

    stem = "bipartite_markov_simulation"
    fig.savefig(output_dir / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(output_dir / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {output_dir / stem}.pdf and .png.")


if __name__ == "__main__":
    generate_bipartite_figure()
