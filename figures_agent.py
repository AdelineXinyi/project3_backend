"""
figures_agent.py
----------------
AGENT 3 — Figure Generation Agent

Input:
    analysis results

Output:
    saved figure paths
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from shared import FINAL_DIR


def run(results: dict) -> list:
    print("=" * 60)
    print("AGENT 3: Figure Generation")
    print("=" * 60)

    by_size = results["by_size"]
    by_decade = results["by_decade"]

    fig_paths = []

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    fig.suptitle(
        "Team Size, Disruption, and Scientific Impact",
        fontsize=13,
        fontweight="bold"
    )

    ax1.plot(
        by_size["team_size"],
        by_size["mean_disruption"],
        "o-",
        linewidth=2,
        markersize=7
    )
    ax1.set_xlabel("Team Size")
    ax1.set_ylabel("Mean Disruption Score")
    ax1.set_title("A. Mean disruption by team size")
    ax1.axhline(0, linestyle="--", linewidth=0.8)
    ax1.grid(True, alpha=0.3)

    ax2.plot(
        by_size["team_size"],
        by_size["mean_citations"],
        "s-",
        linewidth=2,
        markersize=7
    )
    ax2.set_xlabel("Team Size")
    ax2.set_ylabel("Mean Citation Count")
    ax2.set_title("B. Mean citations by team size")
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()

    p1 = FINAL_DIR / "fig1_disruption_teamsize.png"
    plt.savefig(p1, dpi=150, bbox_inches="tight")
    plt.close()

    fig_paths.append(str(p1))
    print(f"  Saved: {p1}")

    fig, ax = plt.subplots(figsize=(10, 5))

    groups = ["Solo (1)", "Small (2)", "Medium (3-4)", "Large (5-10)"]

    for group in groups:
        sub = by_decade[by_decade["size_group"] == group]
        if not sub.empty:
            ax.plot(
                sub["decade"],
                sub["disruption"],
                "o-",
                label=group,
                linewidth=2,
                markersize=6
            )

    ax.set_xlabel("Decade")
    ax.set_ylabel("Mean Disruption Score")
    ax.set_title("Disruption Over Time by Team Size Group")
    ax.axhline(0, linestyle="--", linewidth=0.8)
    ax.legend(title="Team Size")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()

    p2 = FINAL_DIR / "fig2_disruption_time.png"
    plt.savefig(p2, dpi=150, bbox_inches="tight")
    plt.close()

    fig_paths.append(str(p2))
    print(f"  Saved: {p2}\n")

    return fig_paths