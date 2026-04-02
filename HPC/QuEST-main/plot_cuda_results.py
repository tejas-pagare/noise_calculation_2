#!/usr/bin/env python3
"""
plot_cuda_results.py
====================
Generates comparison plots for CUDA and Hybrid benchmark results.

Expected CSV files in build/ directory:
  - cuda_scaling_results.csv
  - hybrid_scaling_results.csv
  - cuda_hea_results.csv
  - hybrid_hea_results.csv

Also compares against OpenMP-only results if available:
  - scaling_results_parallel.csv (from run_all.sh)
  - benchmark_results.csv (from HEA_ps_Seq_vs_Par.cpp)
"""

import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import numpy as np

matplotlib.use('Agg')  # Non-interactive backend

BUILD_DIR = "build"
OUTPUT_DIR = "."  # Save plots in project root


def safe_read_csv(filepath):
    """Read CSV file if it exists, otherwise return None."""
    if os.path.exists(filepath):
        return pd.read_csv(filepath)
    print(f"  Warning: {filepath} not found, skipping.")
    return None


def plot_cuda_scaling(cuda_df, hybrid_df, openmp_df=None):
    """Plot execution time comparison across CUDA, Hybrid, and OpenMP."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Noise Error Calculation: CUDA vs Hybrid vs OpenMP',
                 fontsize=16, fontweight='bold')

    noise_types = ['Dephasing', 'Depolarising', 'AmpDamping', 'BitFlip']

    for idx, noise in enumerate(noise_types):
        ax = axes[idx // 2][idx % 2]

        # CUDA single-thread
        if cuda_df is not None:
            cuda_subset = cuda_df[cuda_df['NoiseType'] == noise]
            if not cuda_subset.empty:
                ax.plot(cuda_subset['NumQubits'],
                        cuda_subset['ExecutionTimeMs'],
                        'o-', label='CUDA (single-thread)', color='#e74c3c',
                        linewidth=2, markersize=6)

        # Hybrid (best thread count per qubit)
        if hybrid_df is not None:
            hybrid_subset = hybrid_df[hybrid_df['NoiseType'] == noise]
            if not hybrid_subset.empty:
                best_hybrid = hybrid_subset.loc[
                    hybrid_subset.groupby('NumQubits')['ExecutionTimeMs'].idxmin()
                ]
                ax.plot(best_hybrid['NumQubits'],
                        best_hybrid['ExecutionTimeMs'],
                        's-', label='Hybrid (best thread)', color='#2ecc71',
                        linewidth=2, markersize=6)

        # OpenMP (single thread = baseline from non-parallel)
        if openmp_df is not None:
            omp_subset = openmp_df[openmp_df['NoiseType'] == noise]
            if not omp_subset.empty:
                # Get single-thread OpenMP results
                omp_single = omp_subset[omp_subset['NumThreads'] == 1]
                if not omp_single.empty:
                    ax.plot(omp_single['NumQubits'],
                            omp_single['ExecutionTimeMs'],
                            '^-', label='OpenMP (1 thread)', color='#3498db',
                            linewidth=2, markersize=6)

        ax.set_title(noise, fontsize=12, fontweight='bold')
        ax.set_xlabel('Number of Qubits')
        ax.set_ylabel('Execution Time (ms)')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.set_yscale('log')

    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, 'cuda_vs_openmp_scaling.png')
    plt.savefig(output_path, dpi=200, bbox_inches='tight')
    print(f"  Saved: {output_path}")
    plt.close()


def plot_error_comparison(cuda_df, hybrid_df, openmp_df=None):
    """Plot error magnitude comparison to verify consistency."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Error Magnitude Comparison: CUDA vs Hybrid vs OpenMP',
                 fontsize=16, fontweight='bold')

    noise_types = ['Dephasing', 'Depolarising', 'AmpDamping', 'BitFlip']

    for idx, noise in enumerate(noise_types):
        ax = axes[idx // 2][idx % 2]

        if cuda_df is not None:
            subset = cuda_df[cuda_df['NoiseType'] == noise]
            if not subset.empty:
                ax.bar(subset['NumQubits'] - 0.2, subset['ErrorMagnitude'],
                       0.2, label='CUDA', color='#e74c3c', alpha=0.8)

        if hybrid_df is not None:
            subset = hybrid_df[hybrid_df['NoiseType'] == noise]
            if not subset.empty:
                # Use single-thread hybrid for fair comparison
                single = subset[subset['NumThreads'] == 1]
                if not single.empty:
                    ax.bar(single['NumQubits'], single['ErrorMagnitude'],
                           0.2, label='Hybrid (1T)', color='#2ecc71',
                           alpha=0.8)

        if openmp_df is not None:
            subset = openmp_df[openmp_df['NoiseType'] == noise]
            if not subset.empty:
                single = subset[subset['NumThreads'] == 1]
                if not single.empty:
                    ax.bar(single['NumQubits'] + 0.2,
                           single['ErrorMagnitude'],
                           0.2, label='OpenMP (1T)', color='#3498db',
                           alpha=0.8)

        ax.set_title(noise, fontsize=12, fontweight='bold')
        ax.set_xlabel('Number of Qubits')
        ax.set_ylabel('Error Magnitude')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, 'error_comparison_cuda_openmp.png')
    plt.savefig(output_path, dpi=200, bbox_inches='tight')
    print(f"  Saved: {output_path}")
    plt.close()


def plot_hea_comparison(cuda_hea_df, hybrid_hea_df, openmp_hea_df=None):
    """Plot HEA benchmark comparisons."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle('HEA Error Calculation: Execution Time Comparison',
                 fontsize=16, fontweight='bold')

    # Subplot 1: Time vs Qubits (fixed layers=50)
    ax = axes[0]
    target_layers = 50

    if cuda_hea_df is not None:
        subset = cuda_hea_df[cuda_hea_df['Layers'] == target_layers]
        if not subset.empty:
            ax.plot(subset['Qubits'], subset['Time'],
                    'o-', label='CUDA Single-Thread', color='#e74c3c',
                    linewidth=2, markersize=6)

    if hybrid_hea_df is not None:
        seq = hybrid_hea_df[
            (hybrid_hea_df['Layers'] == target_layers) &
            (hybrid_hea_df['Mode'] == 'CUDA_Sequential')
        ]
        par = hybrid_hea_df[
            (hybrid_hea_df['Layers'] == target_layers) &
            (hybrid_hea_df['Mode'] == 'Hybrid_Parallel')
        ]
        if not seq.empty:
            ax.plot(seq['Qubits'], seq['Time'],
                    's-', label='Hybrid Sequential (CUDA)', color='#f39c12',
                    linewidth=2, markersize=6)
        if not par.empty:
            ax.plot(par['Qubits'], par['Time'],
                    'D-', label='Hybrid Parallel (OMP+CUDA)', color='#2ecc71',
                    linewidth=2, markersize=6)

    if openmp_hea_df is not None:
        seq = openmp_hea_df[
            (openmp_hea_df['Layers'] == target_layers) &
            (openmp_hea_df['Mode'] == 'Sequential')
        ]
        par = openmp_hea_df[
            (openmp_hea_df['Layers'] == target_layers) &
            (openmp_hea_df['Mode'] == 'Parallel')
        ]
        if not seq.empty:
            ax.plot(seq['Qubits'], seq['Time'],
                    '^-', label='OpenMP Sequential', color='#3498db',
                    linewidth=2, markersize=6)
        if not par.empty:
            ax.plot(par['Qubits'], par['Time'],
                    'v-', label='OpenMP Parallel', color='#9b59b6',
                    linewidth=2, markersize=6)

    ax.set_title(f'Layers = {target_layers}', fontsize=12)
    ax.set_xlabel('Number of Qubits')
    ax.set_ylabel('Time (seconds)')
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_yscale('log')

    # Subplot 2: Speedup of Hybrid over CUDA single-thread
    ax2 = axes[1]
    if hybrid_hea_df is not None:
        seq_data = hybrid_hea_df[hybrid_hea_df['Mode'] == 'CUDA_Sequential']
        par_data = hybrid_hea_df[hybrid_hea_df['Mode'] == 'Hybrid_Parallel']

        if not seq_data.empty and not par_data.empty:
            merged = seq_data.merge(par_data, on=['Qubits', 'Layers'],
                                     suffixes=('_seq', '_par'))
            merged['Speedup'] = merged['Time_seq'] / merged['Time_par']

            for layers in merged['Layers'].unique():
                layer_data = merged[merged['Layers'] == layers]
                ax2.plot(layer_data['Qubits'], layer_data['Speedup'],
                         'o-', label=f'L={layers}', linewidth=2, markersize=5)

    ax2.axhline(y=1.0, color='gray', linestyle='--', alpha=0.5,
                label='No speedup')
    ax2.set_title('Hybrid vs Sequential Speedup', fontsize=12)
    ax2.set_xlabel('Number of Qubits')
    ax2.set_ylabel('Speedup (Seq/Par)')
    ax2.legend(fontsize=8, ncol=2)
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, 'hea_cuda_comparison.png')
    plt.savefig(output_path, dpi=200, bbox_inches='tight')
    print(f"  Saved: {output_path}")
    plt.close()


def plot_speedup_heatmap(hybrid_df):
    """Create a heatmap showing speedup of best hybrid thread over CUDA single-thread."""
    if hybrid_df is None:
        return

    noise_types = hybrid_df['NoiseType'].unique()
    if len(noise_types) == 0:
        return

    fig, axes = plt.subplots(1, len(noise_types), figsize=(5*len(noise_types), 5))
    fig.suptitle('Thread Scaling (Hybrid CUDA+OpenMP): Execution Time (ms)',
                 fontsize=14, fontweight='bold')

    if len(noise_types) == 1:
        axes = [axes]

    for idx, noise in enumerate(noise_types):
        ax = axes[idx]
        subset = hybrid_df[hybrid_df['NoiseType'] == noise]

        if subset.empty:
            continue

        # Create pivot table: threads vs qubits
        pivot = subset.pivot_table(values='ExecutionTimeMs',
                                    index='NumThreads',
                                    columns='NumQubits',
                                    aggfunc='mean')

        im = ax.imshow(pivot.values, aspect='auto', cmap='YlOrRd')
        ax.set_xticks(range(len(pivot.columns)))
        ax.set_xticklabels(pivot.columns)
        ax.set_yticks(range(len(pivot.index)))
        ax.set_yticklabels(pivot.index)
        ax.set_xlabel('Qubits')
        ax.set_ylabel('Threads')
        ax.set_title(noise, fontweight='bold')

        # Add text annotations
        for i in range(len(pivot.index)):
            for j in range(len(pivot.columns)):
                val = pivot.values[i, j]
                if not np.isnan(val):
                    ax.text(j, i, f'{val:.1f}', ha='center', va='center',
                            fontsize=7,
                            color='white' if val > pivot.values.max()*0.6 else 'black')

        plt.colorbar(im, ax=ax, shrink=0.8)

    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, 'hybrid_thread_heatmap.png')
    plt.savefig(output_path, dpi=200, bbox_inches='tight')
    print(f"  Saved: {output_path}")
    plt.close()


def main():
    print("Loading benchmark results...")

    # CUDA results
    cuda_scaling = safe_read_csv(os.path.join(BUILD_DIR, 'cuda_scaling_results.csv'))
    hybrid_scaling = safe_read_csv(os.path.join(BUILD_DIR, 'hybrid_scaling_results.csv'))
    cuda_hea = safe_read_csv(os.path.join(BUILD_DIR, 'cuda_hea_results.csv'))
    hybrid_hea = safe_read_csv(os.path.join(BUILD_DIR, 'hybrid_hea_results.csv'))

    # OpenMP results (from previous runs, if available)
    openmp_scaling = safe_read_csv(os.path.join(BUILD_DIR, 'scaling_results_parallel.csv'))
    # Try the column name from existing CSV
    if openmp_scaling is not None and 'Time(s)' in openmp_scaling.columns:
        openmp_scaling = openmp_scaling.rename(columns={'Time(s)': 'Time'})

    openmp_hea = safe_read_csv(os.path.join(BUILD_DIR, 'benchmark_results.csv'))
    if openmp_hea is None:
        # Also check project root (where HEA_ps_Seq_vs_Par may have written)
        openmp_hea = safe_read_csv('benchmark_results.csv')

    print("\nGenerating plots...")

    # Plot 1: CUDA vs OpenMP scaling
    if cuda_scaling is not None or hybrid_scaling is not None:
        plot_cuda_scaling(cuda_scaling, hybrid_scaling, openmp_scaling)

    # Plot 2: Error magnitude comparison
    if cuda_scaling is not None or hybrid_scaling is not None:
        plot_error_comparison(cuda_scaling, hybrid_scaling, openmp_scaling)

    # Plot 3: HEA comparison
    if cuda_hea is not None or hybrid_hea is not None:
        plot_hea_comparison(cuda_hea, hybrid_hea, openmp_hea)

    # Plot 4: Hybrid thread heatmap
    if hybrid_scaling is not None:
        plot_speedup_heatmap(hybrid_scaling)

    print("\nAll plots generated!")


if __name__ == '__main__':
    main()
