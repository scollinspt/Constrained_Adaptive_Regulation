from pathlib import Path

from simulate_autonomic_sdt import generate_autonomic_figure
from simulate_bipartite_markov_sdt import generate_bipartite_figure
from simulate_tur_sdt import generate_tur_figure


FIGURE_DIR = Path(__file__).resolve().parent / "draft" / "figures"


def main():
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    generate_tur_figure(FIGURE_DIR)
    generate_autonomic_figure(FIGURE_DIR)
    generate_bipartite_figure(FIGURE_DIR)
    print(f"\nAll figures generated in {FIGURE_DIR}.")


if __name__ == "__main__":
    main()
