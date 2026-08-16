from src.states.container_state import ContainerState
from src.model.layer import Layer
from src.model.placement import Placement
from src.model.container import Container
from src.model.warehouse import Warehouse
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
import heapq
from src.visuals.state_visuals import plot_container_state, plot_layer_state
import numpy as np
import multiprocessing as mp
import os
import queue
import random
import time

def worker(
    work_queue,
    result_queue,
    visited,
    lock,
    active_count,
    container_filler,
    s_start,
    n1,
    n2,
):
    # Reser seed
    random.seed(os.getpid() ^ int(time.time_ns() & 0xFFFFFFFF))

    while True:
        try:
            # Obtain a new state
            s = work_queue.get(timeout=0.05)
        except queue.Empty:
            # Check if there are more processes working
            with active_count.get_lock():
                if active_count.value == 0:
                    break  
            continue

        # Set as active process
        with active_count.get_lock():
            active_count.value += 1

        try:
            current_warehouse = s.get_warehouse()
            current_container = s.get_container()

            n_succ = n1 if s == s_start else n2

            best_ldps = container_filler.choose_random_ldp(
                current_container, current_warehouse, n_succ
            )

            # Leaf node
            if not best_ldps:
                result_queue.put((s.get_fitness_value(), s))
            else:
                # Obtain successors
                for ldp in best_ldps:
                    new_layer, new_warehouse = (
                        container_filler.create_new_layer(
                            current_container, current_warehouse, ldp
                        )
                    )
                    s_next = s.add_layer(new_layer, new_warehouse)

                    if s_next is not None:
                        # Safe visited check
                        with lock:
                            if s_next not in visited:
                                visited[s_next] = True
                                work_queue.put(s_next)

        finally:
            # Set as free process
            with active_count.get_lock():
                active_count.value -= 1


class ParallelisedContainerFiller:
    def __init__(self, n1, n2, n_workers, layer_filler):
        self.n1 = n1
        self.n2 = n2
        self.n_workers = n_workers
        self.layer_filler = layer_filler
        self.n_visited_nodes = 0

    def choose_random_ldp(self, container, warehouse, n):
        # Obtain the feasible placements
        placements = []
        for piece in warehouse.get_pieces():
            orientations = [False] if piece.width == piece.length else [False, True]
            for is_rotated in orientations:
                pl = Placement(piece, is_rotated, (0, 0))
                if container.is_feasible_ldp(pl):
                    placements.append((pl, piece.get_packed_value()))
        
        if len(placements) == 0:
            return []
        else:
            # Obtain the weights
            weights = np.array([t[1] for t in placements])
            probabilities = weights / weights.sum()

            # Get the random placements
            indexes = np.random.choice(len(placements), size=min(n, len(placements)), replace=False, p=probabilities)

            return [placements[i][0] for i in indexes]
        
    def fill_container(self, container, warehouse):
        # Create initial state with the first chosen LDP
        s_start = ContainerState(container, warehouse)

        # Shared memory components
        manager = mp.Manager()
        work_queue = manager.Queue()
        result_queue = manager.Queue()
        visited = manager.dict()
        lock = manager.Lock()
        active_count = mp.Value("i", 0)

        # Initial state
        work_queue.put(s_start)
        visited[s_start] = True

        # Start processes
        processes = []
        for i in range(self.n_workers):
            p = mp.Process(
                target=worker,
                args=(
                    work_queue,
                    result_queue,
                    visited,
                    lock,
                    active_count,
                    self,
                    s_start,
                    self.n1,
                    self.n2,
                ),
                name=f"FillWorker-{i+1}",
            )
            p.start()
            processes.append(p)

        for p in processes:
            p.join()

        # Obtain the best result
        s_best = s_start
        best_fitness = s_start.get_fitness_value()

        while not result_queue.empty():
            fitness, s = result_queue.get()
            if fitness > best_fitness:
                best_fitness = fitness
                s_best = s

        self.n_visited_nodes = len(visited)

        return s_best



        

    def create_new_layer(self, container, warehouse, initial_ldp):
        initial_layer = Layer(length=initial_ldp.get_length(), width=container.get_width())

        new_layer_state = self.layer_filler.fill_layer(initial_layer, warehouse, initial_ldp)

        return new_layer_state.get_layer(), new_layer_state.get_warehouse()

    


