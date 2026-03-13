# Reset session
reset session

# Set terminal output to EPS (for publication)
set terminal postscript eps enhanced color font 'Helvetica,16'
set output 'qubits_vs_error_bar.eps'

# Title and axis labels
set title "Average Error by Number of Qubits" font ",20"
set xlabel "Number of Qubits" font ",16"
set ylabel "Average Error" font ",16"

# Grid and styling
set grid y
set style data histograms
set style fill solid border -1
set boxwidth 0.8
set tics font ",14"
set key off

# Rotate x-axis labels (if needed)
set xtics rotate by 45

# Plot command:
# - Skips first line (header)
# - Uses column 1 for xtic labels
# - Column 3 for bar height
# - Adds label values on top of bars

plot 'qubits_vs_error_scaled.csv' using 3:xtic(1) every ::1 with histograms lt rgb "#4E79A7" title "Error", \
     '' using 0:3:(sprintf("%.5f", $3)) every ::1 with labels offset 0,1 center font ",12" notitle

# Close output file
set output
