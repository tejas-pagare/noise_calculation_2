# plot_script.gp

reset session

# Set title and axis labels
set title "Execution Time vs Layers" font ",24"
set xlabel "Layers" font ",20"
set ylabel "Execution Time (s)" font ",20"
set grid

# Legend: horizontal, centered at the top
set key top horizontal center box font ",14" spacing 1.5

# Log scale on Y-axis for large time differences
set logscale y

# Extend Y-axis a bit to avoid data touching top
set yrange [0.001:1000]

# Increase top margin to make room for the legend
set tmargin 6   # Increased from default
set bmargin 4
set lmargin 10
set rmargin 5

# Optional: adjust overall size for better proportion
set size 1.2,1.0  # Wider than default

# Output settings: EPS format
set terminal postscript eps enhanced color font 'Times-Roman,20'
set output 'time_vs_layers_all_qubits.eps'

# Plot style with custom darker colors
set style data linespoints

set style line 1 lc rgb "#003f5c" pt 7 lw 3 # Dark Blue
set style line 2 lc rgb "#ff6e6e" pt 5 lw 3 # Crimson
set style line 3 lc rgb "#2f7fc1" pt 9 lw 3 # Forest Blue
set style line 4 lc rgb "#ffa600" pt 13 lw 3 # Dark Orange
set style line 5 lc rgb "#7a5195" pt 11 lw 3 # Dark Purple
set style line 6 lc rgb "#4ecdc4" pt 15 lw 3 # Deep Teal

# Datafile separator
set datafile separator ","

# Plot command using filtered data from CSV
plot \
    "< awk -F, '$1 == 10 && $3 == \"Sequential\"' benchmark_results.csv" using 2:4 with linespoints linestyle 1 title "10 Qubits -- Sequential", \
    "< awk -F, '$1 == 10 && $3 == \"Parallel\"'   benchmark_results.csv" using 2:4 with linespoints linestyle 2 title "10 Qubits -- Parallel", \
    "< awk -F, '$1 == 15 && $3 == \"Sequential\"' benchmark_results.csv" using 2:4 with linespoints linestyle 3 title "15 Qubits -- Sequential", \
    "< awk -F, '$1 == 15 && $3 == \"Parallel\"'   benchmark_results.csv" using 2:4 with linespoints linestyle 4 title "15 Qubits -- Parallel", \
    "< awk -F, '$1 == 20 && $3 == \"Sequential\"' benchmark_results.csv" using 2:4 with linespoints linestyle 5 title "20 Qubits -- Sequential", \
    "< awk -F, '$1 == 20 && $3 == \"Parallel\"'   benchmark_results.csv" using 2:4 with linespoints linestyle 6 title "20 Qubits -- Parallel"

set output
