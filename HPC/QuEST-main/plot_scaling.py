import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

def generate_scaling_graphs():
    # Load and combine both datasets from build/ 
    try:
        df_par = pd.read_csv('build/scaling_results_parallel.csv')
        df_par['Type'] = 'Parallel (OpenMP)'
    except Exception as e:
        print(f"Error reading parallel CSV: {e}")
        return

    try:
        df_non = pd.read_csv('build/scaling_results_nonparallel.csv')
        df_non['Type'] = 'Non-Parallel'
    except Exception as e:
        print(f"Error reading non-parallel CSV: {e}")
        return

    df = pd.concat([df_par, df_non])

    all_thread_counts = sorted(df_par['NumThreads'].unique())

    # -------------------------------------------------------
    # Graph 1: Execution Time vs. Number of Threads
    # Fixed qubit size: 10 qubits, shows all thread counts 1-8
    # -------------------------------------------------------
    plt.figure(figsize=(12, 6))

    df_n10 = df[df['NumQubits'] == 10].copy()
    np_times = df_n10[df_n10['Type'] == 'Non-Parallel']
    par_times = df_n10[df_n10['Type'] == 'Parallel (OpenMP)'].sort_values('NumThreads')

    sns.lineplot(data=par_times, x='NumThreads', y='ExecutionTimeMs',
                 hue='NoiseType', marker='o', linewidth=2)

    # Draw horizontal dashed lines for the non-parallel baseline
    colors = sns.color_palette()
    noises = df_n10['NoiseType'].unique()
    for idx, noise in enumerate(noises):
        vals = np_times[np_times['NoiseType'] == noise]['ExecutionTimeMs'].values
        if len(vals) > 0:
            plt.axhline(y=vals[0], color=colors[idx], linestyle='--',
                        alpha=0.5, label=f"{noise} (Non-Parallel baseline)")

    plt.title('Strong Scaling: Execution Time vs Thread Count (10 Qubits)\nAll thread counts 1-8 tested')
    plt.xlabel('Number of OpenMP Threads')
    plt.ylabel('Execution Time (ms)')
    plt.xticks(all_thread_counts)
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig('threads_vs_time.png', dpi=300, bbox_inches='tight')
    print("Saved threads_vs_time.png")
    plt.close()

    # -------------------------------------------------------
    # Graph 2: Execution Time vs. Number of Qubits
    # Compares max-thread parallel vs non-parallel
    # -------------------------------------------------------
    plt.figure(figsize=(12, 6))

    max_threads = df_par['NumThreads'].max()
    df_par_max = df[(df['Type'] == 'Parallel (OpenMP)') & (df['NumThreads'] == max_threads)]
    df_non_single = df[df['Type'] == 'Non-Parallel']

    df_compare = pd.concat([df_par_max, df_non_single])
    df_compare['Noise_Implementation'] = df_compare['NoiseType'] + " " + df_compare['Type']

    sns.lineplot(data=df_compare, x='NumQubits', y='ExecutionTimeMs',
                 hue='Noise_Implementation', style='Type', markers=True, linewidth=2)

    plt.title(f"Complexity Scaling: Execution Time vs Qubits\n(Parallel={max_threads} threads vs Non-Parallel)")
    plt.xlabel('Number of Simulated Qubits')
    plt.ylabel('Execution Time (ms)')
    plt.yscale('log')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig('qubits_vs_time.png', dpi=300, bbox_inches='tight')
    print("Saved qubits_vs_time.png")
    plt.close()

if __name__ == "__main__":
    generate_scaling_graphs()
