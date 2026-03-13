set datafile separator ","
set terminal postscript eps enhanced color font 'Times,20'
set output 'noise_vs_error_all_sorted.eps'

set title "Noise Level vs. Average Error"
set xlabel "Noise Level"
set ylabel "Average Error"
set grid
set key right bottom

plot \
'<(tail -n +2 noise_vs_error_density_2_5.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "blue" pt 7 lw 2 title "2 Qubits, 5 Layers", \
'<(tail -n +2 noise_vs_error_density_2_10.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "purple" pt 7 lw 2 title "2 Qubits, 10 Layers", \
'<(tail -n +2 noise_vs_error_density_4_5.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "red" pt 5 lw 2 title "4 Qubits, 5 Layers", \
'<(tail -n +2 noise_vs_error_density_4_10.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "orange" pt 7 lw 2 title "4 Qubits, 10 Layers", \
'<(tail -n +2 noise_vs_error_density_6_5.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "green" pt 9 lw 2 title "6 Qubits, 5 Layers", \
'<(tail -n +2 noise_vs_error_density_6_10.csv | sort -n -t, -k1,1)' using 1:2 with linespoints lt rgb "magenta" pt 7 lw 2 title "6 Qubits, 10 Layers", \


set output
