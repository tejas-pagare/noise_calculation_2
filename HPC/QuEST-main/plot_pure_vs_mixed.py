"""
plot_pure_vs_mixed.py
Reads pure_vs_mixed_results.csv and generates 4 separate graphs:
  - One per noise type (Dephasing, Depolarising, AmpDamping, BitFlip)
  - Each graph: Execution Time (ms, log scale) vs Number of Threads
  - Two lines per graph: Pure State vs Mixed State
"""

import csv
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from collections import defaultdict

# ──────────────────────────────────────────────────────────
# Config
# ──────────────────────────────────────────────────────────
INPUT_CSV   = "pure_vs_mixed_results.csv"
OUTPUT_DIR  = "."          # save PNGs next to the CSV
NOISE_TYPES = ["Dephasing", "Depolarising", "AmpDamping", "BitFlip"]

PURE_COLOR   = "#1f4e79"   # deep blue  (matches reference)
MIXED_COLOR  = "#1a7a40"   # deep green (matches reference)

NOISE_LABEL = {
    "Dephasing":    "Dephasing Noise",
    "Depolarising": "Depolarising Noise",
    "AmpDamping":   "Amplitude Damping Noise",
    "BitFlip":      "Bit-Flip Noise",
}

# ──────────────────────────────────────────────────────────
# Load CSV
# ──────────────────────────────────────────────────────────
# data[noise][state][threads] = time_ms
data = defaultdict(lambda: defaultdict(dict))

with open(INPUT_CSV, newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        noise   = row["NoiseType"]
        state   = row["StateType"]     # "Pure" or "Mixed"
        threads = int(row["NumThreads"])
        time_ms = float(row["ExecutionTimeMs"])
        data[noise][state][threads] = time_ms

# ──────────────────────────────────────────────────────────
# Plot — one figure per noise type
# ──────────────────────────────────────────────────────────
for noise in NOISE_TYPES:
    if noise not in data:
        print(f"[WARN] No data found for noise type: {noise}")
        continue

    pure_data  = data[noise].get("Pure",  {})
    mixed_data = data[noise].get("Mixed", {})

    pure_threads  = sorted(pure_data.keys())
    mixed_threads = sorted(mixed_data.keys())
    pure_times    = [pure_data[t]  for t in pure_threads]
    mixed_times   = [mixed_data[t] for t in mixed_threads]

    fig, ax = plt.subplots(figsize=(9, 6))

    # Lines + markers
    ax.plot(
        pure_threads, pure_times,
        color=PURE_COLOR, linewidth=2, marker="o", markersize=7,
        label="Pure State (statevector, no noise)"
    )
    ax.plot(
        mixed_threads, mixed_times,
        color=MIXED_COLOR, linewidth=2, marker="o", markersize=7,
        label="Mixed State (density matrix + noise)"
    )

    # Log scale Y-axis
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(ticker.ScalarFormatter())
    ax.yaxis.set_minor_formatter(ticker.NullFormatter())

    # Grid
    ax.grid(True, which="both", linestyle="--", linewidth=0.6, alpha=0.7)
    ax.set_axisbelow(True)

    # Labels & title
    ax.set_xlabel("Number of Threads", fontsize=13)
    ax.set_ylabel("Execution Time (ms, log scale)", fontsize=13)
    ax.set_title(
        f"Execution Time vs Thread Count\n({NOISE_LABEL[noise]}, {14} Qubits)",
        fontsize=14, fontweight="bold"
    )

    # X-axis ticks  1,2,3,...,10
    all_threads = sorted(set(pure_threads + mixed_threads))
    ax.set_xticks(all_threads)
    ax.set_xlim(0.5, max(all_threads) + 0.5)

    # Legend
    ax.legend(fontsize=11, loc="upper right")

    # Tight layout & save
    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, f"graph_{noise}.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {out_path}")

print("\nAll graphs generated successfully.")
