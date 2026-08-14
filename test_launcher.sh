#!/bin/bash

export MKL_NUM_THREADS=1
export PYTHONPATH=.

# Detecta el python de tu entorno virtual activo
VENV_PYTHON=$(which python)
ACCOUNT="l_iui_jschoeni_ba-jugarcia_ss26"

# Lanzamos los 4 srun en paralelo con la cuenta y configuración de tu profe
srun --account $ACCOUNT -c 4 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_container_filler src/data/set4/HOPPER/1.json HOPPER_1_3_2 3 2 &
srun --account $ACCOUNT -c 4 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_container_filler src/data/set4/HOPPER/2.json HOPPER_2_3_2 3 2 &
srun --account $ACCOUNT -c 4 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_container_filler src/data/set4/HOPPER/3.json HOPPER_3_3_2 3 2 &
srun --account $ACCOUNT -c 4 --mem=16g $VENV_PYTHON -m src.tests.algorithms.test_container_filler src/data/set4/HOPPER/4.json HOPPER_4_3_2 3 2 &

wait
