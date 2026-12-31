"""Draw the reference RSSI values against distance. It does not use the boards."""

import math
from pathlib import Path

CHART = Path(__file__).parent.parent / "rssi_vs_distance.png"

# Measured with fast-rssi on 31 December 2026, 20 readings at each distance.
# Metres: (mean, lowest, highest) in dBm
REFERENCE = {
    0.32: (-23.1, -26, -22),
    0.60: (-26.0, -28, -25),
    0.90: (-34.8, -36, -32),
    1.10: (-43.4, -44, -42),
    1.30: (-44.7, -47, -44),
}


def free_space(distance):
    """Return the dBm expected without reflections, from the closest reference value."""
    closest = min(REFERENCE)
    return REFERENCE[closest][0] - 20 * math.log10(distance / closest)


def reference_chart():
    # Imported here so that the other programs work without matplotlib.
    import matplotlib.pyplot as plt

    distances = list(REFERENCE)
    means = [mean for mean, _, _ in REFERENCE.values()]
    below = [mean - lowest for mean, lowest, _ in REFERENCE.values()]
    above = [highest - mean for mean, _, highest in REFERENCE.values()]
    curve = [cm / 100 for cm in range(32, 131)]

    figure, axes = plt.subplots(figsize=(8, 4.5))
    axes.plot(curve, [free_space(d) for d in curve], "--", color="gray", label="Free space")
    axes.errorbar(
        distances, means, yerr=[below, above], fmt="-o", capsize=4, label="Measured (mean and range)"
    )
    for distance, mean in zip(distances, means):
        axes.annotate(
            f"{mean:.1f}", (distance, mean), xytext=(8, 6), textcoords="offset points"
        )
    axes.set_title("Reference RSSI vs. distance")
    axes.set_xlabel("Distance between antennas (m)")
    axes.set_ylabel("RSSI (dBm)")
    axes.set_xticks(distances, [f"{d:.2f}" for d in distances])
    axes.set_xlim(0.2, 1.4)
    axes.grid(axis="y", alpha=0.3)
    axes.legend()
    figure.tight_layout()
    figure.savefig(CHART, dpi=200)
    print("Chart saved to", CHART)
    plt.show()
