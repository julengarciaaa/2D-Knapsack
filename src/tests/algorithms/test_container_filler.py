from src.algorithms.layer_filler_sequential import LayerFillerSequential
from src.utils.data_loader import load_warehouse_from_json, load_container_from_json
from src.algorithms.container_filler_rts import ContainerFillerRTS
from src.algorithms.parallelised_container_filler import ParallelisedContainerFiller

import time
import sys
import pandas as pd

def main():
    data_path = sys.argv[1]
    results_file_name = sys.argv[2]
    n1 = int(sys.argv[3])
    n2 = int(sys.argv[4])

    container = load_container_from_json(data_path)
    warehouse = load_warehouse_from_json(data_path)

    total_runs = 30
    n_cores = [i for i in range(1, 21)]
    results = {"Number of cores": n_cores,
               "Time" : [],
               "Number of visited nodes": [],
               "NPR": []}

    layer_filler = LayerFillerSequential()

    for n_core in n_cores:
        if n_core == 1:
            container_filler = ContainerFillerRTS(n1, n2, layer_filler)
        else:
            container_filler = ParallelisedContainerFiller(n1, n2, n_workers=n_core, layer_filler=layer_filler)

        t_total = 0
        total_visited_nodes = 0
        for i in range(30):
            t_start = time.perf_counter()
            solution = container_filler.fill_container(container, warehouse)
            t_end = time.perf_counter()

            total_sec = t_end - t_start
            t_total += total_sec
            total_visited_nodes += container_filler.n_visited_nodes


        mean_time = t_total / total_runs
        mean_visited_nodes = total_visited_nodes / total_runs

        results["Time"].append(mean_time)
        results["Number of visited nodes"].append(mean_visited_nodes)
        results["NPR"].append(mean_visited_nodes / mean_time)

    df = pd.DataFrame(results)

    df.to_csv(results_file_name, index=False)


if __name__ == "__main__":
    main()
