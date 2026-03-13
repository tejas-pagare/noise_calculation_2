// noise_vs_error_density.cpp
#include "quest.h"
#include <fstream>
#include <vector>
#include <omp.h>
#include <cstdlib>
#include <ctime>

using qreal = qreal;

const int NUM_QUBITS = 10;       // Small qubit count for density matrix mode
const int NUM_LAYERS = 5;
const int NUM_RUNS = 5;

std::vector<qreal> NOISE_LEVELS = {
    0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30,
    0.35, 0.40, 0.45, 0.50
};

std::vector<qreal> generateRandomAngles(int numParams) {
    std::vector<qreal> angles(numParams);
    for (int i = 0; i < numParams; ++i)
        angles[i] = ((qreal)rand() / RAND_MAX) * M_PI;
    return angles;
}

void applyHEALayer(Qureg qureg, const std::vector<qreal>& angles, int layerIndex, qreal noise) {
    int offset = layerIndex * NUM_QUBITS * 2;

    for (int qubit = 0; qubit < NUM_QUBITS; ++qubit) {
        qreal rx_angle = angles[offset + qubit * 2];
        qreal ry_angle = angles[offset + qubit * 2 + 1];

        // Apply parameter noise
        rx_angle *= (1 + noise * ((qreal)rand() / RAND_MAX - 0.5));
        ry_angle *= (1 + noise * ((qreal)rand() / RAND_MAX - 0.5));

        applyRotateX(qureg, qubit, rx_angle);
        applyRotateY(qureg, qubit, ry_angle);

        mixDephasing(qureg, qubit, noise); // Physical dephasing
    }

    for (int qubit = 0; qubit < NUM_QUBITS - 1; ++qubit) {
        applyControlledMultiQubitNot(qureg, qubit, new int[1]{qubit + 1}, 1);
    }
}

int main() {
    srand(time(0));
    initQuESTEnv();

    std::ofstream outFile("noise_vs_error_density.csv");
    outFile << "NoiseLevel,AverageError\n";

    #pragma omp parallel for schedule(dynamic)
    for (size_t i = 0; i < NOISE_LEVELS.size(); ++i) {
        qreal noise = NOISE_LEVELS[i];
        qreal totalError = 0.0;

        for (int run = 0; run < NUM_RUNS; ++run) {
            std::vector<qreal> angles = generateRandomAngles(NUM_QUBITS * 2 * NUM_LAYERS);

            Qureg noisyReg = createDensityQureg(NUM_QUBITS);
            Qureg target_pure = createQureg(NUM_QUBITS);

            // Run noisy version (density matrix)
            initZeroState(noisyReg);
            for (int layer = 0; layer < NUM_LAYERS; ++layer) {
                applyHEALayer(noisyReg, angles, layer, noise);
            }

            // Run noiseless version (pure state)
            initZeroState(target_pure);
            for (int layer = 0; layer < NUM_LAYERS; ++layer) {
                applyHEALayer(target_pure, angles, layer, 0.0); // No noise
            }

            // Measure divergence
            qreal fidelity = calcFidelity(noisyReg, target_pure);
            qreal error = 1.0 - fidelity;
            totalError += error;

            destroyQureg(noisyReg);
            destroyQureg(target_pure);
        }

        qreal avgError = totalError / NUM_RUNS;

        #pragma omp critical
        {
            outFile << noise << "," << avgError << "\n";
        }
    }

    outFile.close();
    printf("Noise vs Error simulation complete.\n");

    return 0;
}
