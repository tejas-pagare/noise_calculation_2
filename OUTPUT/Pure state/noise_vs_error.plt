set datafile separator ","
set terminal postscript eps enhanced color font 'Times,20'
set output 'noise_vs_error_all_sorted.eps'

set title "Noise Level vs. Average Error"
set xlabel "Noise Level"
set ylabel "Average Error"
set grid
set key right bottom

plot \
'<(tail -n +2 noise_vs_error_10_25.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "blue" pt 7 lw 2 title "10 Qubits, 25 Layers", \
'<(tail -n +2 noise_vs_error_10_50.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "red" pt 5 lw 2 title "10 Qubits, 50 Layers", \
'<(tail -n +2 noise_vs_error_15_50.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "green" pt 9 lw 2 title "15 Qubits, 50 Layers", \
'<(tail -n +2 noise_vs_error_20_50.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "magenta" pt 11 lw 2 title "20 Qubits, 50 Layers", \
'<(tail -n +2 noise_vs_error_20_25.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "orange" pt 13 lw 2 title "20 Qubits, 25 Layers"

set output
