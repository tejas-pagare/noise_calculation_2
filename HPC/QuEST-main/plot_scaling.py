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
    # Fixed qubit size: 8 qubits, shows all thread counts
    # -------------------------------------------------------
    plt.figure(figsize=(12, 6))

    df_n8 = df[df['NumQubits'] == 8].copy()
    np_times = df_n8[df_n8['Type'] == 'Non-Parallel']
    par_times = df_n8[df_n8['Type'] == 'Parallel (OpenMP)'].sort_values('NumThreads')

    sns.lineplot(data=par_times, x='NumThreads', y='ExecutionTimeMs',
                 hue='NoiseType', marker='o', linewidth=2)

    # Draw horizontal dashed lines for the non-parallel baseline
    colors = sns.color_palette()
    noises = df_n8['NoiseType'].unique()
    for idx, noise in enumerate(noises):
        vals = np_times[np_times['NoiseType'] == noise]['ExecutionTimeMs'].values
        if len(vals) > 0:
            plt.axhline(y=vals[0], color=colors[idx], linestyle='--',
                        alpha=0.5, label=f"{noise} (Non-Parallel baseline)")

    plt.title('Strong Scaling: Execution Time vs Thread Count (8 Qubits)\nAll tested thread counts')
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
    # Compares varying thread counts
    # -------------------------------------------------------
    plt.figure(figsize=(12, 6))

    # Select a subset of threads to avoid a cluttered graph
    selected_threads = [1, 2, 4, 8, 12, 16, 20]
    df_par_subset = df_par[df_par['NumThreads'].isin(selected_threads)].copy()
    
    df_par_subset['Thread_Count'] = df_par_subset['NumThreads'].astype(str) + " Threads"
    
    df_non_sub = df_non.copy()
    df_non_sub['Thread_Count'] = 'Non-Parallel Baseline'
    
    df_compare = pd.concat([df_par_subset, df_non_sub])

    sns.lineplot(data=df_compare, x='NumQubits', y='ExecutionTimeMs',
                 hue='Thread_Count', style='NoiseType', markers=True, linewidth=2)

    plt.title("Complexity Scaling: Execution Time vs Qubits\n(Varying Threads, 2 to 8 Qubits)")
    plt.xlabel('Number of Simulated Qubits')
    plt.ylabel('Execution Time (ms)')
    plt.yscale('log')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig('qubits_vs_time.png', dpi=300, bbox_inches='tight')
    print("Saved qubits_vs_time.png")
    plt.close()

    # --- Print Analysis to Console ---
    print("\n--- Thread Efficiency Analysis (Qubits < 8) ---")
    df_small = df[df['NumQubits'] < 8]
    for qubits in sorted(df_small['NumQubits'].unique()):
        print(f"\nFor {qubits} Qubits:")
        for noise in sorted(df_small['NoiseType'].unique()):
            # Get non-parallel time
            np_data = df_small[(df_small['Type'] == 'Non-Parallel') & (df_small['NumQubits'] == qubits) & (df_small['NoiseType'] == noise)]
            if np_data.empty:
                continue
            np_time = np_data['ExecutionTimeMs'].min()
            
            # Get parallel times
            p_data = df_small[(df_small['Type'] == 'Parallel (OpenMP)') & (df_small['NumQubits'] == qubits) & (df_small['NoiseType'] == noise)]
            
            efficient_threads = p_data[p_data['ExecutionTimeMs'] < np_time]['NumThreads'].tolist()
            if efficient_threads:
                max_efficient = max(efficient_threads)
                print(f"  {noise}: Max threads where Parallel is FASTER than Non-Parallel is {max_efficient} threads.")
            else:
                print(f"  {noise}: Parallel is NEVER faster than Non-Parallel.")
    print("-----------------------------------------------")

if __name__ == "__main__":
    generate_scaling_graphs()
