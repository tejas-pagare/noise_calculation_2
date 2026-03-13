import pandas as pd
import matplotlib.pyplot as plt

# Load the data from the CSV file
file_path = 'noise_vs_error_20_50.csv'
data = pd.read_csv(file_path)

# Sort the data by NoiseLevel for smoother plotting (optional)
data_sorted = data.sort_values(by='NoiseLevel')

# Plotting
plt.figure(figsize=(10, 6))
plt.plot(data_sorted['NoiseLevel'], data_sorted['AverageError'],
         marker='o', linestyle='-', color='darkblue', label='noise_vs_error_20_50.csv')

# Add labels and title
plt.title('Noise Level vs Average Error')
plt.xlabel('Noise Level')
plt.ylabel('Average Error')
plt.grid(True)
plt.legend()
plt.tight_layout()

# Show the plot
plt.show()
