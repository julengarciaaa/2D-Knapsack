from src.algorithms.solver_rts import SolverRTS
from src.algorithms.parallelised_solver import ParallelisedSolver
from src.algorithms.layer_filler_sequential import LayerFillerSequential
from src.algorithms.container_filler_rts import ContainerFillerRTS
from src.utils.data_loader import * 
from src.visuals.state_visuals import *
import sys
import pandas as pd

def main():
    data_path = sys.argv[1]
    n_workers = int(sys.argv[2])
    results_file_name = sys.argv[3]

    n_runs = 30


    container = load_container_from_json(data_path)
    warehouse = load_warehouse_from_json(data_path)


    layer_filler = LayerFillerSequential()
    container_filler = ContainerFillerRTS(3, 2, layer_filler)

    if n_workers == 1:
        solver = SolverRTS(n_pop=30, 
                           n_gen=30,
                           n_rep=10,
                           cxpb=0.5,
                           mutpb=0.5,
                           container_filler=container_filler)
    else:
        solver = ParallelisedSolver(n_pop=30, 
                            n_gen=30,
                            n_rep=10,
                            cxpb=0.5,
                            mutpb=0.5,
                            container_filler=container_filler,
                            n_workers=n_workers)

    dfs = []
    for i in range(n_runs):

        result, df = solver.solve(container, warehouse)
        print(df)
        dfs.append(df)
    
    # Aggregate statistics
    df_total = pd.concat(dfs)

    df_brief = (
        df_total.groupby("gen")
        .agg(
            time_gen_mean=("time_gen", "mean"),
            time_gen_std=("time_gen", "std"),
            avg_fitness_mean=("avg", "mean"), 
            std_fitness_mean=("std", "mean"),
            max_fitness_mean=("max", "mean"),
            max_fitness_best=(
                "max",
                "max",
            ),
            min_fitness_worst=("min", "min"),
        )
        .reset_index()
    )

    df_brief.to_csv(results_file_name, index=False)

    

if __name__ == "__main__":
    main()
