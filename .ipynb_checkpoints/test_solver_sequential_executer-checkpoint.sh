#!/bin/bash

export MKL_NUM_THREADS=1
export PYTHONPATH=.

VENV_PYTHON=$(which python)
ACCOUNT="l_iui_jschoeni_ba-jugarcia_ss26"

srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_solver_sequential src/data/set4/HOPPER/1.json parallelised_solver_HOPPER_1 > parallelised_solver_HOPPER_1.txt &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_solver_sequential src/data/set4/HOPPER/2.json parallelised_solver_HOPPER_2 > parallelised_solver_HOPPER_2.txt &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_solver_sequential src/data/set4/HOPPER/3.json parallelised_solver_HOPPER_3 > parallelised_solver_HOPPER_3.txt &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_solver_sequential src/data/set4/HOPPER/4.json parallelised_solver_HOPPER_4 > parallelised_solver_HOPPER_4.txt &

srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_solver_sequential src/data/set3/JAKOBS/1.json parallelised_solver_JAKOBS_1 > parallelised_solver_JAKOBS_1.txt &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_solver_sequential src/data/set3/JAKOBS/2.json parallelised_solver_JAKOBS_2 > parallelised_solver_JAKOBS_2.txt &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_solver_sequential src/data/set3/JAKOBS/3.json parallelised_solver_JAKOBS_3 > parallelised_solver_JAKOBS_3.txt &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_solver_sequential src/data/set3/JAKOBS/4.json parallelised_solver_JAKOBS_4 > parallelised_solver_JAKOBS_4.txt &

wait
