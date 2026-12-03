"""Rebuild empirical frog or eastern snake sampling figures for Lecture13.

Requires NumPy, pandas, matplotlib. The other lecture diagrams are embedded SVG.
Run with the paired-data directory, e.g.:
  python docs/lectures/assets/Lecture13-build-figures.py \
    --data /Volumes/G-Drive-Herps/Meadow-AfricanFrogs/vcf
For the snake figure used on slide 10:
  python docs/lectures/assets/Lecture13-build-figures.py \
    --dataset snakes --data /path/to/Eastern-Snakes/genotypes
This reads inputs without modifying them and never fits a resistance model.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

DATASETS = {
    "frogs": ["Adeli", "Aforn", "Asylv", "Axeno", "Larg", "Lconc", "Lflav"],
    "snakes": ["Acontortrix", "Dpunctatus", "Fabacura", "Ferytrogramma", "Lgetula",
               "Ltriangulum", "Mflagellum", "Pguttatus", "Sdekayi"],
}
COLORS = ["#087e8b", "#d95d39", "#6963b7", "#2e7046", "#aa6e00", "#b03e7d", "#446d9d", "#8c564b", "#707028"]
INK, PAPER = "#18212b", "#f7f8f6"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--dataset", choices=DATASETS, default="frogs")
    args = parser.parse_args()
    names = DATASETS[args.dataset]
    records = []
    for name in names:
        coords = pd.read_csv(args.data / f"{name}_coords.txt", sep=r"\s+|,",
                             engine="python", header=None, names=["id", "lon", "lat"])
        genos = np.load(args.data / f"{name}_genos.npy", mmap_mode="r", allow_pickle=False)
        assert genos.ndim == 2 and genos.shape[0] == len(coords), name
        assert coords.id.is_unique and np.isfinite(coords[["lon", "lat"]]).all().all(), name
        records.append((name, coords, genos.shape[1]))
    max_count = max(len(coords) for _, coords, _ in records)
    marker_x = 61 if args.dataset == "frogs" else max_count * 1.08
    x_limit = 77 if args.dataset == "frogs" else max_count * 1.36
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15,
                         "text.color": INK, "axes.labelcolor": INK,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "figure.facecolor": PAPER, "axes.facecolor": PAPER,
                         "svg.fonttype": "path"})
    fig, (ax, counts) = plt.subplots(1, 2, figsize=(13, 4.7),
                                    gridspec_kw={"width_ratios": [1, 1.25]})
    rows = []
    for idx, ((name, coords, markers), color) in enumerate(zip(records, COLORS)):
        sites = coords.drop_duplicates(["lon", "lat"])
        # Original coordinates, no jitter. Co-located datasets can obscure one another.
        ax.scatter(sites.lon, sites.lat, s=25, alpha=.7, color=color, label=name)
        y = len(names) - 1 - idx
        counts.plot([len(sites), len(coords)], [y, y], color="#c8cdcd", lw=3, zorder=1)
        counts.scatter(len(coords), y, s=110, facecolors="none", edgecolors=color, lw=2, zorder=2)
        counts.scatter(len(sites), y, s=48, color=color, zorder=3)
        counts.text(marker_x, y, f"{markers:,}", va="center", fontsize=13, color=color)
        rows.append(dict(dataset=name, individuals=len(coords), markers=markers, localities=len(sites)))
    ax.set(xlabel="Longitude (°E)" if args.dataset == "frogs" else "Longitude (°)",
           ylabel="Latitude (°)" if args.dataset == "frogs" else "Latitude (°N)",
           title="Actual sampling coordinates")
    mean_latitude = np.concatenate([coords.lat.to_numpy() for _, coords, _ in records]).mean()
    ax.set_aspect(1 / np.cos(np.deg2rad(mean_latitude)))
    ax.grid(alpha=.15)
    counts.set_yticks(range(len(names)), list(reversed(names)))
    counts.set(xlabel="Count", xlim=(0, x_limit), ylim=(-.7, len(names) + .1), title="Individuals and spatial coverage")
    if args.dataset == "frogs":
        counts.set_xticks([0, 20, 40, 60])
    else:
        ticks = MaxNLocator(nbins=4, integer=True).tick_values(0, max_count)
        counts.set_xticks(ticks[(ticks >= 0) & (ticks <= max_count)])
    counts.scatter([], [], s=65, color=INK, label="Unique localities")
    counts.scatter([], [], s=95, facecolors="none", edgecolors=INK, label="Individuals")
    counts.legend(frameon=False, loc="upper left", bbox_to_anchor=(-.02, 1.0), ncol=2, fontsize=11)
    counts.text(marker_x, len(names) - .25, "Markers", fontsize=12, fontweight="bold")
    counts.spines["left"].set_visible(False)
    counts.tick_params(axis="y", length=0)
    fig.tight_layout(w_pad=3)
    out = Path(__file__).resolve().parent
    prefix = "frog" if args.dataset == "frogs" else "snake"
    fig.savefig(out / f"Lecture13-{prefix}-sampling.svg", bbox_inches="tight", pad_inches=.12)
    pd.DataFrame(rows).to_csv(out / f"Lecture13-{prefix}-inventory.csv", index=False)
    plt.close(fig)
    print(f"Saved {prefix} sampling SVG and inventory ({len(records)} datasets, no model results).")


if __name__ == "__main__":
    main()
