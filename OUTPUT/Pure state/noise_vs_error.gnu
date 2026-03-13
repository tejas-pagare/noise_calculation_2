set datafile separator ","
set terminal postscript eps enhanced color font 'Times-Roman, 18'
set output 'noise_vs_error_plot.eps'

set title "Noise vs Error"
set xlabel "Noise"
set ylabel "Error"
set key outside
set grid

plot \
    'noise_vs_error_10_25.csv' using 1:2 with lines linewidth 2 lc rgb "red" title "10_25", \
    'noise_vs_error_10_50.csv' using 1:2 with lines linewidth 2 lc rgb "blue" title "10_50", \
    'noise_vs_error_15_50.csv' using 1:2 with lines linewidth 2 lc rgb "green" title "15_50", \
    'noise_vs_error_20_25.csv' using 1:2 with lines linewidth 2 lc rgb "orange" title "20_25", \
    'noise_vs_error_20_50.csv' using 1:2 with lines linewidth 2 lc rgb "violet" title "20_50"

