#!/bin/bash

export MKL_NUM_THREADS=1
export PYTHONPATH=.

VENV_PYTHON=$(which python)
ACCOUNT="l_iui_jschoeni_ba-jugarcia_ss26"

srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_solver_sequential src/data/set3/JAKOBS/2.json parallelised_solver_JAKOBS_2 

wait


