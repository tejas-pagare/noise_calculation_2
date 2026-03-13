# Set title and axis labels with larger font
set title "Execution Time vs Thread Count" font ",32"
set xlabel "Number of Threads" font ",32"
set ylabel "Execution Time (s)" font ",32"
set grid
set key top right font ",32"  # Legend font size

# Datafile settings
set datafile separator ","

# Output settings: EPS format with Times-Roman font
set terminal postscript eps enhanced size 10,6 color font 'Times-Roman,20'
set output 'threads_vs_time.eps'

# Plot style
set style data linespoints

# Plot command with line width and point size
plot "threads_vs_time.csv" skip 1 using 1:2 with linespoints lw 3 pt 7 ps 1.5 title "Execution Time"

# Close output
set output
