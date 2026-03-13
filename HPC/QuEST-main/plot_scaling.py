import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def generate_scaling_graphs():
    # Load and combine both datasets
    try:
        df_par = pd.read_csv('scaling_results_parallel.csv')
        df_par['Type'] = 'Parallel (OpenMP)'
    except Exception as e:
        print(f"Error reading parallel CSV: {e}")
        return

    try:
        df_non = pd.read_csv('scaling_results_nonparallel.csv')
        df_non['Type'] = 'Non-Parallel'
    except Exception as e:
        print(f"Error reading non-parallel CSV: {e}")
        return

    df = pd.concat([df_par, df_non])

    # 1. Execution Time vs. Number of Threads (Grouped by Noise Channel)
    plt.figure(figsize=(10, 6))
    
    # Let's fix a common HPC benchmark point, e.g., N=10 Qubits
    df_n10 = df[df['NumQubits'] == 10].copy()
    
    # Non-parallel technically doesn't have threads, so just broadcast its single time across the X-axis for comparison
    np_times = df_n10[df_n10['Type'] == 'Non-Parallel']
    par_times = df_n10[df_n10['Type'] == 'Parallel (OpenMP)']
    
    sns.lineplot(data=par_times, x='NumThreads', y='ExecutionTimeMs', hue='NoiseType', marker='o')
    
    # Draw horizontal dashed lines for the non-parallel baseline for each noise
    colors = sns.color_palette()
    noises = df_n10['NoiseType'].unique()
    for idx, noise in enumerate(noises):
        np_val = np_times[np_times['NoiseType'] == noise]['ExecutionTimeMs'].values[0]
        plt.axhline(y=np_val, color=colors[idx], linestyle='--', alpha=0.5, label=f"{noise} (Non-Parallel)")
        
    plt.title('Strong Scaling: Execution Time vs Threads (10 Qubits)')
    plt.xlabel('Number of OpenMP Threads')
    plt.ylabel('Execution Time (ms)')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.savefig('threads_vs_time.png', dpi=300, bbox_inches='tight')
    print("Saved threads_vs_time.png")
    
    # 2. Execution Time vs. Number of Qubits (Grouped by Noise Channel)
    plt.figure(figsize=(10, 6))
    
    # Extract Max Parallel and Single Non-Parallel
    df_par_max = df[(df['Type'] == 'Parallel (OpenMP)') & (df['NumThreads'] == df['NumThreads'].max())]
    df_non_single = df[df['Type'] == 'Non-Parallel']
    
    df_compare = pd.concat([df_par_max, df_non_single])
    
    # Create a unified label combining Noise and Type for the plot
    df_compare['Noise_Implementation'] = df_compare['NoiseType'] + " " + df_compare['Type']
    
    sns.lineplot(data=df_compare, x='NumQubits', y='ExecutionTimeMs', hue='Noise_Implementation', style='Type', markers=True)
    
    plt.title(f"Complexity Scaling: Execution Time vs Qubits")
    plt.xlabel('Number of simulated Qubits')
    plt.ylabel('Execution Time (ms)')
    plt.yscale('log') # Log scale because density matrix state size grows O(4^N)
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.savefig('qubits_vs_time.png', dpi=300, bbox_inches='tight')
    print("Saved qubits_vs_time.png")

if __name__ == "__main__":
    generate_scaling_graphs()
