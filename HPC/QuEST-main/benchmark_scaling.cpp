#include "quest.h"
#include <fstream>
#include <iostream>
#include <omp.h>
#include <string>
#include <sys/time.h>

// Helper to get time in milliseconds
double get_wall_time() {
  struct timeval time;
  if (gettimeofday(&time, NULL))
    return 0;
  return (double)time.tv_sec * 1000.0 + (double)time.tv_usec * .001;
}

// Function to run a single scaling test and record time
void runScalingBenchmark(QuESTEnv env, int numQubits, int numThreads,
                         std::string noiseType, std::ofstream &outFile) {
  // Adaptive threading: for small qubit counts, overhead dominates — use 1 thread
  int effectiveThreads = (numQubits < 8) ? 1 : numThreads;
  omp_set_num_threads(effectiveThreads);

  Qureg qureg = createDensityQureg(numQubits);
  initZeroState(qureg);

  // Apply some gates to create a generic entangled state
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

  outFile << noiseType << "," << numQubits << "," << numThreads << ","
          << executionTime << "," << error << "\n";
  std::cout << "Ran " << noiseType << " on " << numQubits << " qubits with "
            << effectiveThreads << " threads. Time: " << executionTime
            << "ms, Error: " << error << "\n";

  destroyQureg(qureg);
}

int main(int argc, char **argv) {
  initQuESTEnv();
  QuESTEnv env = getQuESTEnv();

  std::string filename = "scaling_results.csv";
  if (argc > 1) {
    filename = argv[1];
  }
  std::ofstream out(filename, std::ios::trunc);
  out << "NoiseType,NumQubits,NumThreads,ExecutionTimeMs,ErrorMagnitude\n";

  // Test across different thread counts and qubit sizes
  std::vector<int> threadCounts = {1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 18, 20};
  std::vector<int> qubitCounts = {2,  4, 6, 8,
                                  10, 12}; // Density matrices scale at O(4^N),
                                           // larger sizes take much longer
  std::vector<std::string> noises = {"Dephasing", "Depolarising", "AmpDamping",
                                     "BitFlip"};

  for (std::string noise : noises) {
    for (int qubits : qubitCounts) {
      for (int threads : threadCounts) {
        runScalingBenchmark(env, qubits, threads, noise, out);
      }
    }
  }

  // destroyQuESTEnv(env);
  return 0;
}
