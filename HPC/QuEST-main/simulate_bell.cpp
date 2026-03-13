#include "quest.h"
#include <fstream>
#include <string>

// Helper to run a specific noise and reset
void simulateAndTrackNoise(QuESTEnv env, std::string noiseType, qreal noise,
                           std::ofstream &outFile) {
  Qureg qureg = createDensityQureg(2);
  initZeroState(qureg);

  // Create Bell State
  applyHadamard(qureg, 0);
  int target = 1;
  applyControlledMultiQubitNot(qureg, 0, &target, 1);

  qreal error = 0;

  // Apply specific tracked noise
  if (noiseType == "Dephasing") {
    mixDephasingTracked(qureg, 0, noise, &error);
  } else if (noiseType == "Depolarising") {
    mixDepolarisingTracked(qureg, 0, noise, &error);
  } else if (noiseType == "AmpDamping") {
    mixDampingTracked(qureg, 0, noise, &error);
  } else if (noiseType == "BitFlip") {
    // Bit-flip is a Pauli-X channel
    mixPaulisTracked(qureg, 0, noise, 0, 0, &error);
  }

  outFile << noiseType << "," << noise << ",1," << error << "\n";

  destroyQureg(qureg);
}

int main() {
  initQuESTEnv();
  QuESTEnv env = getQuESTEnv();

  std::ofstream out("results.csv", std::ios::app);
  // Write header if file is empty (optional but good for CSV)
  // out << "NoiseType,NoiseProb,UseTracked,MeasuredError\n";

  qreal noise_prob = 0.3;

  // Run all 4 tracked noise models
  simulateAndTrackNoise(env, "Dephasing", noise_prob, out);
  simulateAndTrackNoise(env, "Depolarising", noise_prob, out);
  simulateAndTrackNoise(env, "AmpDamping", noise_prob, out);
  simulateAndTrackNoise(env, "BitFlip", noise_prob, out);

  // destroyQuESTEnv(env);
}
