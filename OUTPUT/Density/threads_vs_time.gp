# plot_threads_vs_time_eps.gp

reset session

# Set title and axis labels
set title "Execution Time vs Thread Count" font ",24"
set xlabel "Number of Threads" font ",20"
set ylabel "Execution Time (s)" font ",20"
set grid
set key top right box font ",16"

# Datafile settings
set datafile separator ","

# Output settings: EPS format
set terminal postscript eps enhanced color font 'Times-Roman,20'
set output 'execution_time_vs_threads.eps'

# Plot style
set style data linespoints
set style line 1 lc rgb "#1f77b4" pt 7 lw 3 ps 1.5 # Nice blue tone

# Plot command
plot 'threads_vs_time.csv' skip 1 using 1:2 linestyle 1 title "Execution Time"

set output
