#!/bin/bash

export MKL_NUM_THREADS=1
export PYTHONPATH=.

VENV_PYTHON=$(which python)
ACCOUNT="l_iui_jschoeni_ba-jugarcia_ss26"

srun --account $ACCOUNT -c 1 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/1.json 1 parallelised_solver_HOPPER_1_1 &
srun --account $ACCOUNT -c 5 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/1.json 5 parallelised_solver_HOPPER_1_5 &
srun --account $ACCOUNT -c 10 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/1.json 10 parallelised_solver_HOPPER_1_10 &
srun --account $ACCOUNT -c 15 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/1.json 15 parallelised_solver_HOPPER_1_15 &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/1.json 20 parallelised_solver_HOPPER_1_20 &

srun --account $ACCOUNT -c 1 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/2.json 1 parallelised_solver_HOPPER_2_1 &
srun --account $ACCOUNT -c 5 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/2.json 5 parallelised_solver_HOPPER_2_5 &
srun --account $ACCOUNT -c 10 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/2.json 10 parallelised_solver_HOPPER_2_10 &
srun --account $ACCOUNT -c 15 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/2.json 15 parallelised_solver_HOPPER_2_15 &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/2.json 20 parallelised_solver_HOPPER_2_20 &

srun --account $ACCOUNT -c 1 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/3.json 1 parallelised_solver_HOPPER_3_1 &
srun --account $ACCOUNT -c 5 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/3.json 5 parallelised_solver_HOPPER_3_5 &
srun --account $ACCOUNT -c 10 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/3.json 10 parallelised_solver_HOPPER_3_10 &
srun --account $ACCOUNT -c 15 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/3.json 15 parallelised_solver_HOPPER_3_15 &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/3.json 20 parallelised_solver_HOPPER_3_20 &

srun --account $ACCOUNT -c 1 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/4.json 1 parallelised_solver_HOPPER_4_1 &
srun --account $ACCOUNT -c 5 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/4.json 5 parallelised_solver_HOPPER_4_5 &
srun --account $ACCOUNT -c 10 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/4.json 10 parallelised_solver_HOPPER_4_10 &
srun --account $ACCOUNT -c 15 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/4.json 15 parallelised_solver_HOPPER_4_15 &
srun --account $ACCOUNT -c 20 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_parallelised_solver src/data/set4/HOPPER/4.json 20 parallelised_solver_HOPPER_4_20 &

wait
