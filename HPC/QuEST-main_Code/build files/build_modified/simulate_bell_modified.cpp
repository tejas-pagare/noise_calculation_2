#include "quest.h"
#include <fstream>
#include <vector>
#include <omp.h> // For omp_get_wtime()

using qreal = qreal;

// Function to generate all four Bell states
void createBellState(Qureg qureg, int bellIndex) {
    initZeroState(qureg); // Start from |00>

    switch (bellIndex) {
        case 0: // |Φ⁺> = 1/√2(|00⟩ + |11⟩)
            applyHadamard(qureg, 0);
            applyControlledMultiQubitNot(qureg, 0, new int[1]{1}, 1);
            break;

        case 1: // |Φ⁻> = 1/√2(|00⟩ - |11⟩)
            applyHadamard(qureg, 0);
            applyPauliZ(qureg, 0); // Add Z gate
            applyControlledMultiQubitNot(qureg, 0, new int[1]{1}, 1);
            break;

        case 2: // |Ψ⁺> = 1/√2(|01⟩ + |10⟩)
            applyHadamard(qureg, 0);
            applyControlledMultiQubitNot(qureg, 0, new int[1]{1}, 1);
            applyPauliX(qureg, 1); // Flip second qubit
            break;

        case 3: // |Ψ⁻> = 1/√2(|01⟩ - |10⟩)
            applyHadamard(qureg, 0);
            applyControlledMultiQubitNot(qureg, 0, new int[1]{1}, 1);
            applyPauliX(qureg, 1); // Flip second qubit
            applyPauliZ(qureg, 0); // Add Z gate
            break;

        default:
            printf("Invalid Bell state index: %d\n", bellIndex);
            exit(1);
    }
}

// Simulate a Bell state under specified noise level and tracking mode
void simulateBell(Qureg qureg, qreal noise, bool useTracked, std::ofstream& outFile, int bellIndex, double& timeTaken) {
    double start = omp_get_wtime();

    createBellState(qureg, bellIndex);

    qreal totalError = 0;
    for (int qubit = 0; qubit < 2; ++qubit) {
        qreal error = 0;
        if (useTracked)
            mixDephasingTracked(qureg, qubit, noise, &error);
        else
            mixDephasing(qureg, qubit, noise);
        totalError += error;
    }

    totalError /= 2; // Average over both qubits

    outFile << "Bell," << bellIndex << "," << noise << "," << useTracked << "," << totalError << "\n";

    double end = omp_get_wtime();
    timeTaken = end - start;
}

int main() {
    initQuESTEnv();
    QuESTEnv env = getQuESTEnv();

    Qureg qureg = createDensityQureg(2);

    std::ofstream out("results.csv", std::ios::trunc);
    out << "Circuit,BellIndex,NoiseProbability,UseTracked,MeasuredError\n";

    std::vector<qreal> noiseLevels = {0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3};
    std::vector<int> bellIndices = {0, 1, 2, 3};

    double totalStart = omp_get_wtime();

    for (auto noise : noiseLevels) {
        for (int bellIdx : bellIndices) {
            double time1 = 0, time2 = 0;

            simulateBell(qureg, noise, false, out, bellIdx, time1); // No tracking
            simulateBell(qureg, noise, true, out, bellIdx, time2);  // With tracking

            printf("Bell=%d, Noise=%.2f, No Tracking: %.5f s, With Tracking: %.5f s\n",
                   bellIdx, noise, time1, time2);
        }
    }

    double totalEnd = omp_get_wtime();
    double totalTime = totalEnd - totalStart;

    destroyQureg(qureg);

    printf("\nTotal simulation time: %.5f seconds\n", totalTime);

    return 0;
}
