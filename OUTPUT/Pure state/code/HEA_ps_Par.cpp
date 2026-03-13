// HEA_ps_Par.cpp
#include "quest.h"
#include <cstdio>
#include <fstream>
#include <vector>
#include <omp.h>
#include <cstdlib>
#include <ctime>

using qreal = qreal;

const qreal FIXED_NOISE = 0.5;
const std::vector<int> QUBIT_RANGE = {10, 15, 20, 25};
const std::vector<int> LAYER_RANGE = {10, 25, 50, 75, 100};
const int NUM_RUNS = 5;

std::vector<qreal> generateRandomAngles(int numParams) {
    std::vector<qreal> angles(numParams);
    for (int i = 0; i < numParams; ++i)
        angles[i] = ((qreal)rand() / RAND_MAX) * M_PI;
    return angles;
}

void applyNoisyHEALayer(Qureg qureg, const std::vector<qreal>& angles, int layerIndex, qreal noise) {
    int numQubits = qureg.numQubits;
    int offset = layerIndex * numQubits * 2;

    for (int qubit = 0; qubit < numQubits; ++qubit) {
        qreal rx_angle = angles[offset + qubit * 2];
        qreal ry_angle = angles[offset + qubit * 2 + 1];

        if (noise > 0) {
            rx_angle *= (1 + noise * ((qreal)rand() / RAND_MAX - 0.5));
            ry_angle *= (1 + noise * ((qreal)rand() / RAND_MAX - 0.5));
        }

        applyRotateX(qureg, qubit, rx_angle);
        applyRotateY(qureg, qubit, ry_angle);
    }

    for (int qubit = 0; qubit < numQubits - 1; ++qubit) {
        applyControlledMultiQubitNot(qureg, qubit, new int[1]{qubit + 1}, 1);
    }
}

int main() {
    srand(time(0));
    initQuESTEnv();

    std::ofstream resultFile("benchmark_parallel.csv");
    resultFile << "Qubits,Layers,Time(s),AvgError\n";

    for (int NUM_QUBITS : QUBIT_RANGE) {
        for (int NUM_LAYERS : LAYER_RANGE) {

            int totalParams = NUM_QUBITS * 2 * NUM_LAYERS;
            qreal par_total_error = 0.0;
            double par_start = omp_get_wtime();

            #pragma omp parallel reduction(+:par_total_error)
            {
                #pragma omp for schedule(dynamic, 2)
                for (int run = 0; run < NUM_RUNS; ++run) {
                    std::vector<qreal> angles = generateRandomAngles(totalParams);

                    Qureg noisyReg = createQureg(NUM_QUBITS);
                    Qureg cleanReg = createQureg(NUM_QUBITS);

                    initZeroState(noisyReg);
                    initZeroState(cleanReg);

                    for (int layer = 0; layer < NUM_LAYERS; ++layer) {
                        applyNoisyHEALayer(noisyReg, angles, layer, FIXED_NOISE);
                        applyNoisyHEALayer(cleanReg, angles, layer, 0.0); // No noise
                    }

                    par_total_error += (1.0 - calcFidelity(noisyReg, cleanReg));

                    destroyQureg(noisyReg);
                    destroyQureg(cleanReg);
                }
            }

            double par_end = omp_get_wtime();
            double par_avg_time = (par_end - par_start) / NUM_RUNS;
            qreal par_avg_error = par_total_error / NUM_RUNS;

            resultFile << NUM_QUBITS << "," << NUM_LAYERS << ","
                       << par_avg_time << "," << par_avg_error << "\n";

            printf("Q=%2d L=%3d | Par=%.4fs Error=%.6f\n",
                   NUM_QUBITS, NUM_LAYERS,
                   par_avg_time, par_avg_error);
        }
    }

    resultFile.close();
    printf("Parallel benchmark complete.\n");

    return 0;
}
