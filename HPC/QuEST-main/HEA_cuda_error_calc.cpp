// HEA_cuda_error_calc.cpp
// CUDA-only (single-thread) HEA error calculation
// Build with: -DENABLE_CUDA=ON -DENABLE_MULTITHREADING=OFF
#include "quest.h"

#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <sys/time.h>
#include <vector>

using qreal = qreal;

const qreal FIXED_NOISE = 0.5; // Small parameter noise level

// Function Declarations
std::vector<qreal> generateRandomAngles(int numParams);
void applyNoisyHEALayer(Qureg qureg, const std::vector<qreal> &angles,
                        int layerIndex, qreal noise, int numQubits);

// Helper to get wall time in seconds
double get_wall_time_sec() {
  struct timeval time;
  if (gettimeofday(&time, NULL))
    return 0;
  return (double)time.tv_sec + (double)time.tv_usec * 1e-6;
}

int main() {
  srand(time(0));
  initQuESTEnv();

  // Define ranges
  const std::vector<int> QUBIT_RANGE = {10, 15, 20, 25, 30};
  const std::vector<int> LAYER_RANGE = {10, 25, 50, 75, 100};

  const int NUM_RUNS = 5;

  std::ofstream resultFile("cuda_hea_results.csv");
  if (!resultFile.is_open()) {
    printf("Error: Could not open cuda_hea_results.csv\n");
    return -1;
  }

  resultFile << "Qubits,Layers,Mode,Time,AvgError\n";

  for (int NUM_QUBITS : QUBIT_RANGE) {
    for (int NUM_LAYERS : LAYER_RANGE) {

      int totalParams = NUM_QUBITS * 2 * NUM_LAYERS;
      std::vector<qreal> fixedAngles = generateRandomAngles(totalParams);

      // CUDA Single-Thread Execution
      qreal total_error = 0.0;
      double start = get_wall_time_sec();

      for (int run = 0; run < NUM_RUNS; ++run) {
        Qureg qureg = createQureg(NUM_QUBITS);
        initZeroState(qureg);

        for (int layer = 0; layer < NUM_LAYERS; ++layer) {
          applyNoisyHEALayer(qureg, fixedAngles, layer, FIXED_NOISE,
                             NUM_QUBITS);
        }

        Qureg target = createQureg(NUM_QUBITS);
        initZeroState(target);

        qreal fidelity = calcFidelity(qureg, target);
        total_error += (1.0 - fidelity);

        destroyQureg(qureg);
        destroyQureg(target);
      }

      double end = get_wall_time_sec();
      double elapsed = end - start;
      qreal avg_error = total_error / NUM_RUNS;

      // Write to CSV
      resultFile << NUM_QUBITS << "," << NUM_LAYERS << ",CUDA_SingleThread,"
                 << elapsed << "," << avg_error << "\n";

      // Print progress
      printf("Q=%2d L=%3d | CUDA_SingleThread=%.4fs Error=%.6f\n", NUM_QUBITS,
             NUM_LAYERS, elapsed, avg_error);
    }
  }

  resultFile.close();
  printf("CUDA single-thread HEA benchmark complete. Results saved to "
         "cuda_hea_results.csv\n");

  return 0;
}

// Generate random angles between 0 and pi
std::vector<qreal> generateRandomAngles(int numParams) {
  std::vector<qreal> angles(numParams);
  for (int i = 0; i < numParams; ++i)
    angles[i] = ((qreal)rand() / RAND_MAX) * M_PI;
  return angles;
}

// Apply one noisy HEA layer
void applyNoisyHEALayer(Qureg qureg, const std::vector<qreal> &angles,
                        int layerIndex, qreal noise, int numQubits) {
  int offset = layerIndex * numQubits * 2;

  for (int qubit = 0; qubit < numQubits; ++qubit) {
    qreal rx_angle = angles[offset + qubit * 2];
    qreal ry_angle = angles[offset + qubit * 2 + 1];

    rx_angle *= (1 + noise * ((qreal)rand() / RAND_MAX - 0.5));
    ry_angle *= (1 + noise * ((qreal)rand() / RAND_MAX - 0.5));

    applyRotateX(qureg, qubit, rx_angle);
    applyRotateY(qureg, qubit, ry_angle);
  }

  for (int qubit = 0; qubit < numQubits - 1; ++qubit) {
    applyControlledMultiQubitNot(qureg, qubit, new int[1]{qubit + 1}, 1);
  }
}
