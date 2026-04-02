// benchmark_scaling_cuda.cpp
// CUDA-only (single-thread CPU) noise error benchmark using QuEST
// Build with: -DENABLE_CUDA=ON -DENABLE_MULTITHREADING=OFF
#include "quest.h"
#include <fstream>
#include <iostream>
#include <string>
#include <sys/time.h>

// Helper to get wall time in milliseconds
double get_wall_time() {
  struct timeval time;
  if (gettimeofday(&time, NULL))
    return 0;
  return (double)time.tv_sec * 1000.0 + (double)time.tv_usec * .001;
}

// Run a single scaling test and record time + error
void runScalingBenchmark(int numQubits, std::string noiseType,
                         std::ofstream &outFile) {

  Qureg qureg = createDensityQureg(numQubits);
  initZeroState(qureg);

  // Create a generic entangled state
  applyHadamard(qureg, 0);
  for (int i = 0; i < numQubits - 1; i++) {
    int target = i + 1;
    applyControlledMultiQubitNot(qureg, i, &target, 1);
  }

  qreal error = 0;
  qreal noise = 0.1;

  double startTime = get_wall_time();

  // Apply specific tracked noise onto Qubit 0
  if (noiseType == "Dephasing") {
    mixDephasingTracked(qureg, 0, noise, &error);
  } else if (noiseType == "Depolarising") {
    mixDepolarisingTracked(qureg, 0, noise, &error);
  } else if (noiseType == "AmpDamping") {
    mixDampingTracked(qureg, 0, noise, &error);
  } else if (noiseType == "BitFlip") {
    mixPaulisTracked(qureg, 0, noise, 0, 0, &error);
  }

  double executionTime = get_wall_time() - startTime;

  outFile << noiseType << "," << numQubits << ",1," << executionTime << ","
          << error << "\n";
  std::cout << "Ran " << noiseType << " on " << numQubits
            << " qubits (CUDA single-thread). Time: " << executionTime
            << "ms, Error: " << error << "\n";

  destroyQureg(qureg);
}

int main(int argc, char **argv) {
  initQuESTEnv();

  std::string filename = "cuda_scaling_results.csv";
  if (argc > 1) {
    filename = argv[1];
  }
  std::ofstream out(filename, std::ios::trunc);
  out << "NoiseType,NumQubits,NumThreads,ExecutionTimeMs,ErrorMagnitude\n";

  // Test across different qubit sizes (density matrix)
  std::vector<int> qubitCounts = {2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12};
  std::vector<std::string> noises = {"Dephasing", "Depolarising", "AmpDamping",
                                     "BitFlip"};

  for (std::string noise : noises) {
    for (int qubits : qubitCounts) {
      runScalingBenchmark(qubits, noise, out);
    }
  }

  out.close();
  std::cout << "CUDA single-thread benchmark complete. Results in " << filename
            << "\n";
  return 0;
}
