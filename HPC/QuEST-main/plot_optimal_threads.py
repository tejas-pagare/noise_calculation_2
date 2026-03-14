import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import glob

def get_latest_run_csv(filename):
    """Try to load a CSV from the most recent run_N folder, or from build/."""
    # Find highest run_N
    existing_runs = glob.glob('run_*')
    best_run = None
    max_num = 0
    for r in existing_runs:
        try:
            num = int(r.split('_')[1])
            if num > max_num:
                max_num = num
                best_run = r
        except ValueError:
            pass

    paths_to_try = []
    if best_run:
        paths_to_try.append(os.path.join(best_run, filename))
    paths_to_try.append(os.path.join('build', filename))
    paths_to_try.append(filename)

    for p in paths_to_try:
        if os.path.exists(p):
            print(f"  Loading: {p}")
            return pd.read_csv(p)

    raise FileNotFoundError(f"Could not find {filename} in any run_N or build/ folder.")


def generate_optimal_thread_graphs():
    print("Loading parallel benchmark CSV...")
    try:
        df = get_latest_run_csv('scaling_results_parallel.csv')
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return

    # Ensure correct types
    df['NumQubits'] = df['NumQubits'].astype(int)
    df['NumThreads'] = df['NumThreads'].astype(int)

    qubit_counts = sorted(df['NumQubits'].unique())
    noise_types = df['NoiseType'].unique()

    # --- Graph A: Optimal Thread Count per Qubit Size ---
    # For each (noise_type, qubit_count), find the thread count with min execution time
    optimal_rows = []
    for noise in noise_types:
        for qubits in qubit_counts:
            subset = df[(df['NoiseType'] == noise) & (df['NumQubits'] == qubits)]
            if subset.empty:
                continue
            best_idx = subset['ExecutionTimeMs'].idxmin()
            best_row = subset.loc[best_idx]
            optimal_rows.append({
                'NoiseType': noise,
                'NumQubits': qubits,
                'OptimalThreads': int(best_row['NumThreads']),
                'MinTimeMs': best_row['ExecutionTimeMs']
            })

    df_opt = pd.DataFrame(optimal_rows)

    plt.figure(figsize=(10, 6))
    sns.lineplot(
        data=df_opt,
        x='NumQubits',
        y='OptimalThreads',
        hue='NoiseType',
        markers=True,
        style='NoiseType',
        linewidth=2
    )
    plt.title('Adaptive Threading: Optimal Thread Count vs Number of Qubits')
    plt.xlabel('Number of Simulated Qubits')
    plt.ylabel('Optimal Thread Count (lowest exec time)')
    plt.xticks(qubit_counts)
    plt.yticks(range(1, df['NumThreads'].max() + 1))
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    out_file = 'optimal_threads_vs_qubits.png'
    plt.savefig(out_file, dpi=300, bbox_inches='tight')
    print(f"Saved {out_file}")

    # --- Graph B: Execution Time vs Thread Count for each Qubit Size ---
    # Separate subplot per noise type, lines = qubit sizes
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()
    palette = sns.color_palette('husl', len(qubit_counts))

    for idx, noise in enumerate(noise_types):
        ax = axes[idx]
        df_noise = df[df['NoiseType'] == noise]
        for q_idx, qubits in enumerate(qubit_counts):
            subset = df_noise[df_noise['NumQubits'] == qubits].sort_values('NumThreads')
            if subset.empty:
                continue
            ax.plot(
                subset['NumThreads'],
                subset['ExecutionTimeMs'],
                marker='o',
                label=f'{qubits} Qubits',
                color=palette[q_idx],
                linewidth=2
            )
            # Mark the optimal point
            best = subset.loc[subset['ExecutionTimeMs'].idxmin()]
            ax.scatter(
                best['NumThreads'],
                best['ExecutionTimeMs'],
                color=palette[q_idx],
                s=120,
                zorder=5,
                marker='*'
            )

        ax.set_title(f'{noise}: Exec Time vs Thread Count')
        ax.set_xlabel('Number of Threads')
        ax.set_ylabel('Execution Time (ms)')
        ax.set_yscale('log')
        ax.set_xticks(sorted(df['NumThreads'].unique()))
        ax.legend(fontsize=8)
        ax.grid(True, linestyle='--', alpha=0.7)

    plt.suptitle('All Thread Counts Tested per Qubit Size\n(★ = Optimal Thread Count)', fontsize=14)
    plt.tight_layout()
    out_file2 = 'threads_vs_time_detailed.png'
    plt.savefig(out_file2, dpi=300, bbox_inches='tight')
    print(f"Saved {out_file2}")

    print("\n--- Optimal Thread Summary ---")
    print(df_opt.to_string(index=False))


if __name__ == '__main__':
    generate_optimal_thread_graphs()
