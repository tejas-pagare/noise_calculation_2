#include "quest.h"
#include <fstream>
#include <iostream>
#include <omp.h>
#include <string>
#include <vector>

// ─────────────────────────────────────────────
// Config
// ─────────────────────────────────────────────
const int NUM_QUBITS =
    14; // fixed: feasible for both pure (256 KB) and mixed (~4 GB)
const int NUM_RUNS = 3;       // average over runs to smooth timing noise
const qreal NOISE_PROB = 0.1; // noise probability for all channels

// ─────────────────────────────────────────────
// Apply the same gate circuit to any qureg
// H on qubit 0, then chain of CNOTs: 0→1, 1→2, …, (N-2)→(N-1)
// ─────────────────────────────────────────────
void applyCircuit(Qureg qureg) {
  applyHadamard(qureg, 0);
  for (int i = 0; i < NUM_QUBITS - 1; i++) {
    int tgt = i + 1;
    applyControlledMultiQubitNot(qureg, i, &tgt, 1);
  }
}

// ─────────────────────────────────────────────
// Pure state benchmark (statevector, gates only, no noise)
// Returns execution time in milliseconds
// ─────────────────────────────────────────────
double benchmarkPureState() {
  double total = 0.0;
  for (int r = 0; r < NUM_RUNS; r++) {
    Qureg qureg = createQureg(NUM_QUBITS);
    initZeroState(qureg);

    double t0 = omp_get_wtime();
    applyCircuit(qureg);
    double t1 = omp_get_wtime();

    total += (t1 - t0) * 1000.0;
    destroyQureg(qureg);
  }
  return total / NUM_RUNS;
}

// ─────────────────────────────────────────────
// Mixed state benchmark (density matrix, gates + noise)
// Returns execution time in milliseconds
// ─────────────────────────────────────────────
double benchmarkMixedState(const std::string &noiseType) {
  double total = 0.0;
  for (int r = 0; r < NUM_RUNS; r++) {
    Qureg qureg = createDensityQureg(NUM_QUBITS);
    initZeroState(qureg);

    double t0 = omp_get_wtime();

    applyCircuit(qureg);

    qreal err = 0;
    if (noiseType == "Dephasing") {
      mixDephasingTracked(qureg, 0, NOISE_PROB, &err);
    } else if (noiseType == "Depolarising") {
      mixDepolarisingTracked(qureg, 0, NOISE_PROB, &err);
    } else if (noiseType == "AmpDamping") {
      mixDampingTracked(qureg, 0, NOISE_PROB, &err);
    } else if (noiseType == "BitFlip") {
      // Bit-flip = Pauli-X channel (probX = noise, probY/Z = 0)
      mixPaulisTracked(qureg, 0, NOISE_PROB, 0.0, 0.0, &err);
    }

    double t1 = omp_get_wtime();

    total += (t1 - t0) * 1000.0;
    destroyQureg(qureg);
  }
  return total / NUM_RUNS;
}

// ─────────────────────────────────────────────
// Main
// ─────────────────────────────────────────────
int main(int argc, char **argv) {
  initQuESTEnv();

  std::string filename = "pure_vs_mixed_results.csv";
  if (argc > 1)
    filename = argv[1];

  std::ofstream out(filename, std::ios::trunc);
  out << "NoiseType,StateType,NumQubits,NumThreads,ExecutionTimeMs\n";

  std::vector<std::string> noises = {"Dephasing", "Depolarising", "AmpDamping",
                                     "BitFlip"};
  std::vector<int> threads = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};

  for (const auto &noise : noises) {
    for (int t : threads) {
      omp_set_num_threads(t);

      // ── Pure state ──
      double pureTime = benchmarkPureState();
      out << noise << ",Pure," << NUM_QUBITS << "," << t << "," << pureTime
          << "\n";
      std::cout << "[Pure ] " << noise << " | threads=" << t
                << " | time=" << pureTime << " ms\n";

      // ── Mixed state ──
      double mixedTime = benchmarkMixedState(noise);
      out << noise << ",Mixed," << NUM_QUBITS << "," << t << "," << mixedTime
          << "\n";
      std::cout << "[Mixed] " << noise << " | threads=" << t
                << " | time=" << mixedTime << " ms\n";

      out.flush();
    }
    std::cout << "\n";
  }

  std::cout << "Done! Results written to " << filename << "\n";
  return 0;
}
