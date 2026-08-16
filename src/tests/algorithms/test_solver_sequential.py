from src.algorithms.solver_rts import SolverRTS
from src.algorithms.parallelised_solver import ParallelisedSolver
from src.algorithms.layer_filler_sequential import LayerFillerSequential
from src.algorithms.layer_filler_rts import LayerFillerRTS
from src.algorithms.container_filler_rts import ContainerFillerRTS
from src.utils.data_loader import * 
from src.visuals.state_visuals import *
import sys
import pandas as pd
import pickle

def main():
    data_path = sys.argv[1]
    results_file_name = sys.argv[2]

    n_runs = 30

    # Load problem instance
    container = load_container_from_json(data_path)
    warehouse = load_warehouse_from_json(data_path)

    # Prepare layer fillers
    layer_filler1 = LayerFillerSequential()
    layer_filler2 = LayerFillerRTS(3, 2)

    # Prepare container fillers
    container_filler1 = ContainerFillerRTS(3, 2, layer_filler1)
    container_filler2 = ContainerFillerRTS(3, 2, layer_filler2)

    # Initialise solvers
    solver1 = ParallelisedSolver(n_pop=30, 
                            n_gen=30,
                            n_rep=10,
                            cxpb=0.5,
                            mutpb=0.5,
                            container_filler=container_filler1,
                            n_workers=20)

    solver2 = ParallelisedSolver(n_pop=30, 
                                n_gen=30,
                                n_rep=10,
                                cxpb=0.5,
                                mutpb=0.5,
                                container_filler=container_filler2,
                                n_workers=20)



    # Execute tests
    dfs_solver1 = []
    dfs_solver2 = []

    results_solver1 = []
    results_solver2 = []

    for i in range(n_runs):
        print("Executing sequential solver.")
        result1, df1 = solver1.solve(container, warehouse)
        dfs_solver1.append(df1)
        results_solver1.append(result1)

        print("Executing rts solver.")
        result2, df2 = solver2.solve(container, warehouse)
        dfs_solver2.append(df2)
        results_solver2.append(result2)
    
    # Aggregate statistics
    df_total1 = pd.concat(dfs_solver1)
    df_total2 = pd.concat(dfs_solver2)

    df_brief1 = (
        df_total1.groupby("gen")
        .agg(
            time_gen_mean=("time_gen", "mean"),
            time_gen_std=("time_gen", "std"),
            avg_fitness_mean=("avg", "mean"), 
            std_fitness_mean=("std", "mean"),
            max_fitness_mean=("max", "mean"),
            max_fitness_best=("max", "max"),
            min_fitness_worst=("min", "min"),
            avg_fr=("avg_fr", "mean"),
            avg_vr=("avg_vr", "mean"),
            avg_pr=("avg_pr", "mean")
        )
        .reset_index()
    )

    df_brief2 = (
            df_total2.groupby("gen")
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
                avg_fr=("avg_fr", "mean"),
                avg_vr=("avg_vr", "mean"),
                avg_pr=("avg_pr", "mean")
            )
            .reset_index()
        )

    # Save statistics
    df_brief1.to_csv(results_file_name + "_sequential", index=False)
    df_brief2.to_csv(results_file_name + "_rts", index=False)

    # Save the obtained best solution
    best_result1 = max(results_solver1, key=lambda x: x.get_fitness_value())
    best_result2 = max(results_solver2, key=lambda x: x.get_fitness_value())

    with open(results_file_name + "_sequential.pkl", "wb") as f:
        pickle.dump(best_result1, f)

    with open(results_file_name + "_rts.pkl", "wb") as f:
        pickle.dump(best_result2, f)

if __name__ == "__main__":
    main()
