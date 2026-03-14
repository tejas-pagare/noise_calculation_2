#!/bin/bash

# Exit on error
set -e

echo "========================================"
echo "    QuEST Adaptive OpenMP Benchmark     "
echo "========================================"

# --- Detect OS and set OpenMP flags accordingly ---
OS="$(uname -s)"
if [ "$OS" = "Darwin" ]; then
    # macOS: clang needs explicit -Xclang -fopenmp + Homebrew libomp
    LIBOMP_PREFIX=$(brew --prefix libomp 2>/dev/null || echo "")
    if [ -z "$LIBOMP_PREFIX" ]; then
        echo "ERROR: libomp not found. Run: brew install libomp"
        exit 1
    fi
    CXX_FLAGS="-Xclang -fopenmp -I${LIBOMP_PREFIX}/include"
    LINKER_FLAGS="-L${LIBOMP_PREFIX}/lib -lomp"
    echo "  [OS] macOS detected -- using Homebrew libomp at $LIBOMP_PREFIX"
else
    # Linux: g++ supports -fopenmp natively, no extra paths needed
    CXX_FLAGS="-fopenmp"
    LINKER_FLAGS="-fopenmp"
    echo "  [OS] Linux detected -- using native g++ OpenMP"
fi

# --- STEP 1: PARALLEL BUILD & EXECUTION ---
echo ""
echo "[1/4] Building the Parallel framework (OpenMP)..."
mkdir -p build
cd build

cmake .. \
    -DUSER_SOURCE=../benchmark_scaling.cpp \
    -DOUTPUT_EXE=scaling_bm \
    -DENABLE_MULTITHREADING=ON \
    -DCMAKE_CXX_FLAGS="${CXX_FLAGS}" \
    -DCMAKE_EXE_LINKER_FLAGS="${LINKER_FLAGS}" \
    -DCMAKE_SHARED_LINKER_FLAGS="${LINKER_FLAGS}"

make -j $(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)

# Set library path for runtime
export LD_LIBRARY_PATH=.
export DYLD_LIBRARY_PATH=.

echo ""
echo "[2/4] Running Parallel Benchmarks..."

if [ -f "./scaling_bm" ]; then
    echo " -> Running Parallel Adaptive Benchmarks..."
    ./scaling_bm scaling_results_parallel.csv
else
    echo " -> Error: scaling_bm not built!"
    exit 1
fi

# --- STEP 2: NON-PARALLEL BUILD & EXECUTION ---
echo ""
echo "[3/4] Rebuilding framework for Non-Parallel baseline..."
cmake .. \
    -DUSER_SOURCE=../benchmark_scaling.cpp \
    -DOUTPUT_EXE=scaling_bm_nonparallel \
    -DENABLE_MULTITHREADING=OFF \
    -DCMAKE_CXX_FLAGS="${CXX_FLAGS}" \
    -DCMAKE_EXE_LINKER_FLAGS="${LINKER_FLAGS}" \
    -DCMAKE_SHARED_LINKER_FLAGS="${LINKER_FLAGS}"

make -j $(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)

if [ -f "./scaling_bm_nonparallel" ]; then
    echo " -> Running Non-Parallel Benchmarks..."
    ./scaling_bm_nonparallel scaling_results_nonparallel.csv
else
    echo " -> Error: scaling_bm_nonparallel not built!"
    exit 1
fi

# Go back to project root for Python scripts
cd ..

echo ""
echo "[4/4] Generating Graphs..."

if [ -f "plot_scaling.py" ]; then
    python3 plot_scaling.py
else
    echo " -> Warning: plot_scaling.py not found."
fi

if [ -f "plot_optimal_threads.py" ]; then
    python3 plot_optimal_threads.py
else
    echo " -> Warning: plot_optimal_threads.py not found."
fi

echo ""
echo "========================================"
echo "    Execution Complete!                 "
echo "    Graphs saved in project root.       "
echo "========================================"
