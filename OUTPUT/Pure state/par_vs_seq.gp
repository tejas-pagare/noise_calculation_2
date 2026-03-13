# beautified_plot.gp

# Set title and axis labels
set title "Execution Time vs Circuit Depth (Layers)" font ",24"
set xlabel "Circuit Depth (Layers)" font ",20"
set ylabel "Execution Time (s)" font ",20"
set grid

# Place legend outside the plot on the right
set key right center box font ",14" spacing 1.5

# Log scale on Y-axis for better visibility across wide range
set logscale y

# Increase graph size
set size 1.5,1.0  # Width: 1.5x, Height: 1x (default is 1,1)

# Adjust margins to give more room for legend and labels
set lmargin 10
set rmargin 12   # Extra space on right for legend
set tmargin 2
set bmargin 5

# Datafile settings
set datafile separator ","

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

# Plot command using filtered data from CSV
plot \
    "< tail -n +2 benchmark_results.csv | awk -F, '$1 == 10 && $3 == \"Sequential\"'" using 2:4 with linespoints linestyle 1 title "Q10 Sequential", \
    "< tail -n +2 benchmark_results.csv | awk -F, '$1 == 10 && $3 == \"Parallel\"'"   using 2:4 with linespoints linestyle 2 title "Q10 Parallel", \
    "< tail -n +2 benchmark_results.csv | awk -F, '$1 == 15 && $3 == \"Sequential\"'" using 2:4 with linespoints linestyle 3 title "Q15 Sequential", \
    "< tail -n +2 benchmark_results.csv | awk -F, '$1 == 15 && $3 == \"Parallel\"'"   using 2:4 with linespoints linestyle 4 title "Q15 Parallel", \
    "< tail -n +2 benchmark_results.csv | awk -F, '$1 == 20 && $3 == \"Sequential\"'" using 2:4 with linespoints linestyle 5 title "Q20 Sequential", \
    "< tail -n +2 benchmark_results.csv | awk -F, '$1 == 20 && $3 == \"Parallel\"'"   using 2:4 with linespoints linestyle 6 title "Q20 Parallel"
