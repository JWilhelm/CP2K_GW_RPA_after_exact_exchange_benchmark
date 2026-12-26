#!/bin/bash
# Runs all tests with 4 MPI ranks x 2 OpenMP threads each, one after the other. Arguments: <binary> <output folder>
export OMP_NUM_THREADS=2; HERE=$(cd "$(dirname "$0")" && pwd)
for input in "$HERE"/inputs/*_HF_RI_RS*.inp "$HERE"/inputs/*_four_centre.inp; do
  test=$(basename "$input" .inp); mkdir -p "$HERE/$2/$test"; cd "$HERE/$2/$test" || exit 1
  cp "$HERE/inputs/REGTEST_BASIS" .
  mpirun --bind-to none -np 4 "$1" -i "$input" -o run.out > run.err 2>&1
  rm -f REGTEST_BASIS
done
