// noise_vs_error.cpp
#include "quest.h"
#include <fstream>
#include <vector>
#include <omp.h>
#include <cstdlib>
#include <ctime>

using qreal = qreal;

const int NUM_QUBITS = 20;         // Adjust based on RAM
const int NUM_LAYERS = 50;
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

        // Apply parameter noise only in noisy version
        if (noise > 0) {
            rx_angle *= (1 + noise * ((qreal)rand() / RAND_MAX - 0.5));
            ry_angle *= (1 + noise * ((qreal)rand() / RAND_MAX - 0.5));
        }

        applyRotateX(qureg, qubit, rx_angle);
        applyRotateY(qureg, qubit, ry_angle);
    }

    // Entanglement layer
    for (int qubit = 0; qubit < NUM_QUBITS - 1; ++qubit) {
        applyControlledMultiQubitNot(qureg, qubit, new int[1]{qubit + 1}, 1);
    }
}

int main() {
    srand(time(0));
    initQuESTEnv();

    std::ofstream outFile("noise_vs_error.csv");
    outFile << "NoiseLevel,AverageError\n";

    #pragma omp parallel for schedule(dynamic)
    for (size_t i = 0; i < NOISE_LEVELS.size(); ++i) {
        qreal noise = NOISE_LEVELS[i];
        qreal totalError = 0.0;

        for (int run = 0; run < NUM_RUNS; ++run) {
            // Generate same angles for both simulations
            int totalParams = NUM_QUBITS * 2 * NUM_LAYERS;
            std::vector<qreal> angles = generateRandomAngles(totalParams);

            // Run noiseless simulation
            Qureg noiseless = createQureg(NUM_QUBITS);
            initZeroState(noiseless);

            for (int layer = 0; layer < NUM_LAYERS; ++layer) {
                applyHEALayer(noiseless, angles, layer, 0.0); // No noise
            }

            // Run noisy simulation
            Qureg noisy = createQureg(NUM_QUBITS);
            initZeroState(noisy);

            for (int layer = 0; layer < NUM_LAYERS; ++layer) {
                applyHEALayer(noisy, angles, layer, noise);
            }

            // Measure fidelity between noiseless and noisy states
            qreal fidelity = calcFidelity(noiseless, noisy);
            qreal error = 1.0 - fidelity;

            totalError += error;

            // Clean up
            destroyQureg(noiseless);
            destroyQureg(noisy);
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
