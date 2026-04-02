#!/bin/bash
# run_cuda_benchmark.sh
# =====================================================
#   QuEST CUDA + Hybrid (OpenMP+CUDA) Benchmark Runner
# =====================================================
# Run this script on a Linux machine with NVIDIA GPU and CUDA toolkit.
#
# Prerequisites:
#   - NVIDIA GPU driver installed
#   - CUDA toolkit (nvcc) installed
#   - CMake >= 3.21
#   - g++ with C++20 support
#   - libomp-dev (for hybrid mode)
#
# Usage:
#   chmod +x run_cuda_benchmark.sh
#   ./run_cuda_benchmark.sh

set -e

echo "========================================================"
echo "   QuEST CUDA + Hybrid (OpenMP+CUDA) Error Benchmarks   "
echo "========================================================"

# --- Check prerequisites ---
echo ""
echo "[Pre-check] Verifying environment..."

if ! command -v nvcc &> /dev/null; then
    echo "ERROR: nvcc not found. Install CUDA toolkit first."
    exit 1
fi
echo "  [OK] nvcc found: $(nvcc --version | grep 'release' | head -1)"

if ! command -v cmake &> /dev/null; then
    echo "ERROR: cmake not found."
    exit 1
fi
echo "  [OK] cmake found: $(cmake --version | head -1)"

if ! command -v g++ &> /dev/null; then
    echo "ERROR: g++ not found."
    exit 1
fi
echo "  [OK] g++ found: $(g++ --version | head -1)"

NCPU=$(nproc 2>/dev/null || echo 4)

# --- STEP 1: CUDA-ONLY BUILD & EXECUTION ---
echo ""
echo "==========================================="
echo "[1/4] Building QuEST with CUDA only (no OpenMP)..."
echo "==========================================="
mkdir -p build
cd build

cmake .. \
    -DENABLE_CUDA=ON \
    -DENABLE_MULTITHREADING=OFF \
    -DENABLE_DISTRIBUTION=OFF \
    -DUSER_SOURCE=../benchmark_scaling_cuda.cpp \
    -DOUTPUT_EXE=benchmark_cuda \
    -DCMAKE_BUILD_TYPE=Release

make -j $NCPU

# Set library path for runtime
export LD_LIBRARY_PATH=.:$LD_LIBRARY_PATH

echo ""
echo "[2/4] Running CUDA-only Noise Scaling Benchmark..."
if [ -f "./benchmark_cuda" ]; then
    ./benchmark_cuda cuda_scaling_results.csv
    echo "  -> Results saved to build/cuda_scaling_results.csv"
else
    echo "  ERROR: benchmark_cuda not built!"
    exit 1
fi

# Now build and run HEA CUDA error calc
echo ""
echo "  Building HEA CUDA error calc..."
cmake .. \
    -DENABLE_CUDA=ON \
    -DENABLE_MULTITHREADING=OFF \
    -DENABLE_DISTRIBUTION=OFF \
    -DUSER_SOURCE=../HEA_cuda_error_calc.cpp \
    -DOUTPUT_EXE=hea_cuda \
    -DCMAKE_BUILD_TYPE=Release

make -j $NCPU

echo "  Running HEA CUDA single-thread benchmark..."
if [ -f "./hea_cuda" ]; then
    ./hea_cuda
    echo "  -> Results saved to build/cuda_hea_results.csv"
else
    echo "  ERROR: hea_cuda not built!"
    exit 1
fi

# --- STEP 2: HYBRID (OpenMP+CUDA) BUILD & EXECUTION ---
echo ""
echo "==========================================="
echo "[3/4] Building QuEST with CUDA + OpenMP (Hybrid)..."
echo "==========================================="

cmake .. \
    -DENABLE_CUDA=ON \
    -DENABLE_MULTITHREADING=ON \
    -DENABLE_DISTRIBUTION=OFF \
    -DUSER_SOURCE=../benchmark_scaling_hybrid.cpp \
    -DOUTPUT_EXE=benchmark_hybrid \
    -DCMAKE_BUILD_TYPE=Release

make -j $NCPU

echo ""
echo "[4/4] Running Hybrid (CUDA+OpenMP) Benchmarks..."
if [ -f "./benchmark_hybrid" ]; then
    ./benchmark_hybrid hybrid_scaling_results.csv
    echo "  -> Results saved to build/hybrid_scaling_results.csv"
else
    echo "  ERROR: benchmark_hybrid not built!"
    exit 1
fi

# Now build and run HEA Hybrid error calc
echo ""
echo "  Building HEA Hybrid error calc..."
cmake .. \
    -DENABLE_CUDA=ON \
    -DENABLE_MULTITHREADING=ON \
    -DENABLE_DISTRIBUTION=OFF \
    -DUSER_SOURCE=../HEA_hybrid_error_calc.cpp \
    -DOUTPUT_EXE=hea_hybrid \
    -DCMAKE_BUILD_TYPE=Release

make -j $NCPU

echo "  Running HEA Hybrid benchmark..."
if [ -f "./hea_hybrid" ]; then
    ./hea_hybrid
    echo "  -> Results saved to build/hybrid_hea_results.csv"
else
    echo "  ERROR: hea_hybrid not built!"
    exit 1
fi

# --- Go back to project root ---
cd ..

echo ""
echo "==========================================="
echo "  Generating Plots..."
echo "==========================================="

if [ -f "plot_cuda_results.py" ]; then
    python3 plot_cuda_results.py
    echo "  -> Plots generated."
else
    echo "  Warning: plot_cuda_results.py not found. Skipping plot generation."
fi

echo ""
echo "========================================================"
echo "    All CUDA Benchmarks Complete!                        "
echo "    CSV results are in the build/ directory.             "
echo "========================================================"
echo ""
echo "Output files:"
echo "  build/cuda_scaling_results.csv    - CUDA single-thread noise benchmark"
echo "  build/hybrid_scaling_results.csv  - Hybrid (CUDA+OpenMP) noise benchmark"
echo "  build/cuda_hea_results.csv        - CUDA single-thread HEA error calc"
echo "  build/hybrid_hea_results.csv      - Hybrid HEA error calc"
