#!/bin/bash

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export PYTHONPATH=.

VENV_PYTHON=$(which python)

srun -p compute -w m08-19 --ntasks=1 --cpus-per-task=1 --mem=2G $VENV_PYTHON -m src.tests.algorithms.test_layer_filler_rts
srun -p compute -w m08-19 --ntasks=1 --cpus-per-task=1 --mem=2G $VENV_PYTHON -m src.tests.algorithms.test_layer_filler_sequential