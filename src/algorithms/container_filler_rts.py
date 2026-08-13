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

class ContainerFillerRTS:
    def __init__(self, n1, n2, layer_filler):
        self.n1 = n1
        self.n2 = n2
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
        
        best_fitness = s_start.get_fitness_value()
        s_best = s_start
        s_set = [s_start]
        visited = {s_start}
        is_root = True
            
        while s_set:
            s = s_set.pop()
            
            current_warehouse = s.get_warehouse()
            current_container = s.get_container()

            if is_root:
                n_succ = self.n1
                is_root = False
            else:
                n_succ = self.n2
            
            best_ldps = self.choose_random_ldp(current_container, current_warehouse, n_succ)
            
            # Leaf node
            if not best_ldps:
                if s.get_fitness_value() > best_fitness:
                    s_best = s
                    best_fitness = s.get_fitness_value()
            else:
                for ldp in best_ldps:
                    new_layer, new_warehouse = self.create_new_layer(current_container, current_warehouse, ldp)
                    s_next = s.add_layer(new_layer, new_warehouse)
                    
                    if s_next is not None and s_next not in visited:
                        visited.add(s_next)
                        s_set.append(s_next)

        self.n_visited_nodes = len(visited)
        
        return s_best
        

    def create_new_layer(self, container, warehouse, initial_ldp):
        initial_layer = Layer(length=initial_ldp.get_length(), width=container.get_width())

        new_layer_state = self.layer_filler.fill_layer(initial_layer, warehouse, initial_ldp)

        return new_layer_state.get_layer(), new_layer_state.get_warehouse()

    


