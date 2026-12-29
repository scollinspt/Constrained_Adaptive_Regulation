from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import null_space, pinv


FIGURE_DIR = Path(__file__).resolve().parent / "draft" / "figures"


def build_bipartite_rates(d, U, c=1.0, k_plant=1.0, k_ctrl=4.0, coupling=2.5):
    g_fb = coupling * U * (c / (0.3 + c))
    rates = {
        "plant_10_x0": k_plant * np.exp(0.6 * d),
        "plant_01_x0": k_plant * np.exp(-0.2 * d),
        "plant_10_x1": k_plant * np.exp(0.6 * d - g_fb),
        "plant_01_x1": k_plant * np.exp(-0.2 * d + g_fb),
    }
    controller_rate = k_ctrl * U
    rates.update(
        {
            "controller_10_y0": controller_rate * np.exp(-1.2),
            "controller_01_y0": controller_rate * np.exp(1.2),
            "controller_10_y1": controller_rate * np.exp(1.2),
            "controller_01_y1": controller_rate * np.exp(-1.2),
        }
    )

    matrix = np.zeros((4, 4))
    matrix[1, 0], matrix[0, 1] = (
        rates["controller_10_y0"],
        rates["controller_01_y0"],
    )
    matrix[3, 2], matrix[2, 3] = (
        rates["controller_10_y1"],
        rates["controller_01_y1"],
    )
    matrix[2, 0], matrix[0, 2] = (
        rates["plant_10_x0"],
        rates["plant_01_x0"],
    )
    matrix[3, 1], matrix[1, 3] = (
        rates["plant_10_x1"],
        rates["plant_01_x1"],
    )
    for column in range(4):
        matrix[column, column] = -np.sum(matrix[:, column])
    return matrix


def compute_tur_precision(d, U, c=0.85):
    """Compute entropy per cycle and coherent-cycle precision."""
    matrix = build_bipartite_rates(d, U, c)
    stationary = np.abs(null_space(matrix)[:, 0])
    stationary /= np.sum(stationary)

    entropy_rate = 0.0
    for target in range(4):
        for source in range(4):
            if (
                target != source
                and matrix[target, source] > 0
                and matrix[source, target] > 0
            ):
                entropy_rate += (
                    matrix[target, source]
                    * stationary[source]
                    * np.log(
                        (matrix[target, source] * stationary[source])
                        / (matrix[source, target] * stationary[target])
                    )
                )

    increment = np.zeros((4, 4))
    increment[2, 0] = 1.0
    increment[0, 2] = -1.0
    cycle_current = np.sum(increment * matrix * stationary[None, :])
    cycle_period = 1.0 / abs(cycle_current)
    entropy_per_cycle = entropy_rate * cycle_period

    matrix_inverse = pinv(matrix)
    activity = np.sum((increment**2) * matrix * stationary[None, :])
    current_vector = np.sum(increment * matrix * stationary[None, :], axis=0)
    twice_diffusivity = activity - 2.0 * np.sum(
        current_vector * (matrix_inverse @ current_vector)
    )
    coherent_cycles = abs(cycle_current) / twice_diffusivity
    return entropy_per_cycle, coherent_cycles


def generate_tur_figure(output_dir=FIGURE_DIR):
    """Generate the TUR precision figure in the manuscript figure directory."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    demand_values = np.linspace(0.3, 4.5, 50)
    entropy_high, precision_high = zip(
        *[compute_tur_precision(d, U=1.0) for d in demand_values]
    )
    entropy_low, precision_low = zip(
        *[compute_tur_precision(d, U=0.25) for d in demand_values]
    )

    plt.rcParams.update({"font.family": "serif", "font.size": 10, "figure.dpi": 300})
    fig, ax = plt.subplots(figsize=(6.2, 4.3))
    reference = np.linspace(
        0.1, max(max(entropy_high), max(entropy_low)) * 1.05, 200
    )
    ax.plot(
        reference,
        0.5 * reference,
        "k--",
        lw=1.4,
        label=r"TUR bound ($\mathcal{N}=\Delta S/2$)",
    )
    ax.plot(
        entropy_high,
        precision_high,
        color="#1b7837",
        lw=2.2,
        label=r"High decision latitude ($\mathcal{U}=1.0$)",
    )
    ax.plot(
        entropy_low,
        precision_low,
        color="#d73027",
        lw=2.2,
        label=r"Restricted decision latitude ($\mathcal{U}=0.25$)",
    )
    ax.set_xlabel(r"Entropy production per regulatory cycle ($\Delta S$)")
    ax.set_ylabel(r"Coherent regulatory cycles ($\mathcal{N}$)")
    ax.set_title("TUR precision under decision-latitude constraint")
    ax.set_xlim(0, min(14, max(max(entropy_high), max(entropy_low))))
    ax.set_ylim(0, max(4.5, max(precision_high) * 1.1, max(precision_low) * 1.1))
    ax.legend(loc="upper left", frameon=True)
    ax.grid(True, linestyle="--", alpha=0.3)

    stem = "tur_precision_bound"
    fig.savefig(output_dir / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(output_dir / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    metrics = {
        "max_high": float(max(precision_high)),
        "max_low": float(max(precision_low)),
    }
    print(
        f"Saved {output_dir / stem}.pdf and .png; "
        f"maximum plotted precision: {metrics['max_high']:.2f} / "
        f"{metrics['max_low']:.2f}."
    )
    return metrics


if __name__ == "__main__":
    generate_tur_figure()
