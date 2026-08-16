from deap import base, creator, tools
import numpy as np
import random
import pandas as pd
import copy
import os
from src.states.container_state import ContainerState
from src.model.warehouse import Warehouse
from src.model.container import Container
from src.visuals.state_visuals import plot_container_state
import time
from concurrent.futures import ProcessPoolExecutor

def generate_individual_worker(args):
    container, warehouse, container_filler = args

    # Reset seed
    random.seed(os.getpid() ^ int(time.time_ns() & 0xFFFFFFFF))

    container_state = container_filler.fill_container(container, warehouse)

    return container_state

def mutate_worker(individual, container_filler):
    # Sort the layers acording to their filling rate
    layers = [l for l in individual.container.get_layers()]
    layers.sort(key=lambda x: x.get_filling_rate(), reverse=True)

    # Calculate the number of layers to copy to the new solution (at most 50% of them)
    max_layers = max(1, len(layers) // 2) 
    n_layers = random.randint(0, max_layers)

    # Initialize the new state's atributes
    new_container = Container(individual.container.length, individual.container.width)
    new_warehouse = Warehouse(copy.copy((individual.warehouse.original_inventory)))
    new_state = ContainerState(new_container, new_warehouse)

    # Add the best n_layers layers of the parent
    placed_layers = 0
    for layer in layers:
        if new_state.is_feasible_layer(layer):
            new_state = new_state.add_layer(layer)
            placed_layers += 1

            if placed_layers == n_layers:
                break

    # Complete the solution
    new_state = container_filler.fill_container(new_state.get_container(), 
                                                        new_state.get_warehouse())

    return new_state

def crossover_worker(ind1, ind2, container_filler):
    # Sort the layers acording to their filling rate
    layers = [l for l in ind1.container.get_layers()]
    layers.extend([l for l in ind2.container.get_layers()])
    layers.sort(key=lambda x: x.get_filling_rate(), reverse=True)

    # Calculate the number of layers to copy to the new solution (at most 50% of them)
    max_layers = max(1, len(layers) // 2) 
    n_layers = random.randint(0, max_layers)

    # Initialize the new state's atributes
    new_container = Container(ind1.container.length, ind1.container.width)
    new_warehouse = Warehouse(copy.copy(ind1.warehouse.original_inventory))
    new_state = ContainerState(new_container, new_warehouse)

    # Add the best layers of the parents
    for layer in layers:
        if new_state.container.is_feasible_layer(layer):
            new_state = new_state.add_layer(layer)
        if len(new_state.container.layers) == n_layers:
            break

    # Complete the solution
    new_state = container_filler.fill_container(new_state.get_container(), 
                                                        new_state.get_warehouse())

    return new_state

def reproduce_worker(args):
    op_type, parent1, parent2, container_filler = args

    # Reset seed
    random.seed(os.getpid() ^ int(time.time_ns() & 0xFFFFFFFF))

    if op_type == "mate":
        return crossover_worker(parent1, parent2, container_filler)
    else: # mutation
        return mutate_worker(parent1, container_filler)

class ParallelisedSolver:
    def __init__(self, n_pop, n_gen, n_rep, cxpb, mutpb, container_filler, n_workers):
        self.container_filler = container_filler
        self.n_pop = n_pop
        self.n_gen = n_gen
        self.n_rep = n_rep
        self.cxpb = cxpb
        self.mutpb = mutpb
        self.n_workers = n_workers

        # Types' configuration
        if not hasattr(creator, "FitnessMax"):
            creator.create("FitnessMax", base.Fitness, weights=(1.0,))
        if not hasattr(creator, "Individual"):
            creator.create("Individual", ContainerState, fitness=creator.FitnessMax)

        # Toolbox initialization
        self.toolbox = base.Toolbox()
        self._configure_toolbox()

        # Create statistics for the individuals
        self.stats = tools.Statistics(key=lambda ind: ind.fitness.values)

        # Define the metrics of interest
        self.stats.register("avg", np.mean)
        self.stats.register("std", np.std)
        self.stats.register("min", np.min)
        self.stats.register("max", np.max)

        self.logbook = tools.Logbook()
        self.logbook.header = [
            "gen", "nevals", "time_gen",
            "best_fitness", "avg_fitness",
            "best_fr", "avg_fr",
            "best_vr", "avg_vr",
            "best_pr", "avg_pr"
        ] + self.stats.fields

    def _configure_toolbox(self):
        # Genetic operators' registration
        self.toolbox.register("evaluate", self.evaluate)
        self.toolbox.register("mate", self.crossover)
        self.toolbox.register("mutate", self.mutate)
        self.toolbox.register("select", tools.selBest)

    def evaluate(self, individual):
        fitness = individual.get_fitness_value()

        return (fitness,)

    def generate_initial_population(self, n_pop, container, warehouse):
        tasks = [
            (container, warehouse, self.container_filler) 
            for i in range(n_pop)
        ]

        states = []
        with ProcessPoolExecutor(max_workers=self.n_workers) as executor:
            states = list(
                executor.map(generate_individual_worker, tasks)
            )

        population = []

        for state in states:
            ind = creator.Individual(
                container=state.get_container(),
                warehouse=state.get_warehouse()
            )
            ind.fitness.values = (ind.container.get_filling_rate(),)
            population.append(ind)

        return population
    
    def crossover(self, ind1, ind2):
        # Sort the layers acording to their filling rate
        layers = [l for l in ind1.container.get_layers()]
        layers.extend([l for l in ind2.container.get_layers()])
        layers.sort(key=lambda x: x.get_filling_rate(), reverse=True)

        # Calculate the number of layers to copy to the new solution (at most 50% of them)
        max_layers = max(1, len(layers) // 2) 
        n_layers = random.randint(0, max_layers)

        # Initialize the new state's atributes
        new_container = Container(ind1.container.length, ind1.container.width)
        new_warehouse = Warehouse(copy.copy(ind1.warehouse.original_inventory))
        new_state = ContainerState(new_container, new_warehouse)

        # Add the best layers of the parents
        for layer in layers:
            if new_state.container.is_feasible_layer(layer):
                new_state = new_state.add_layer(layer)
            if len(new_state.container.layers) == n_layers:
                break

        # Complete the solution
        new_state = self.container_filler.fill_container(new_state.get_container(), 
                                                         new_state.get_warehouse())
        
        child = creator.Individual(
            container=new_state.get_container(),
            warehouse=new_state.get_warehouse()
        )

        return child, child

    def mutate(self, individual):
        # Sort the layers acording to their filling rate
        layers = [l for l in individual.container.get_layers()]
        layers.sort(key=lambda x: x.get_filling_rate(), reverse=True)

        # Calculate the number of layers to copy to the new solution (at most 50% of them)
        max_layers = max(1, len(layers) // 2) 
        n_layers = random.randint(0, max_layers)

        # Initialize the new state's atributes
        new_container = Container(individual.container.length, individual.container.width)
        new_warehouse = Warehouse(copy.copy((individual.warehouse.original_inventory)))
        new_state = ContainerState(new_container, new_warehouse)

        # Add the best n_layers layers of the parent
        placed_layers = 0
        for layer in layers:
            if new_state.is_feasible_layer(layer):
                new_state = new_state.add_layer(layer)
                placed_layers += 1

                if placed_layers == n_layers:
                    break

        # Complete the solution
        new_state = self.container_filler.fill_container(new_state.get_container(), 
                                                         new_state.get_warehouse())
        
        child = creator.Individual(
            container=new_state.get_container(),
            warehouse=new_state.get_warehouse()
        )

        return child,

    def get_log(self):
        # Extract the columns of the logbook logbook
        gen = self.logbook.select("gen")
        fit_max = self.logbook.select("max")
        fit_avg = self.logbook.select("avg")
        fit_std = self.logbook.select("std")

        df_results = pd.DataFrame({
            "generation": gen,
            "max_fitness": fit_max,
            "avg_fitness": fit_avg,
            "std_dev": fit_std
        })

        return df_results

    def solve(self, container, warehouse):
        # Generate the initial population
        pop = self.generate_initial_population(self.n_pop, container, warehouse)

        # Assess the initial population
        fitnesses = list(map(self.toolbox.evaluate, pop))
        for ind, fit in zip(pop, fitnesses):
            ind.fitness.values = fit 

        with ProcessPoolExecutor(max_workers=self.n_workers) as executor:
            # Evolutive cycle
            for g in range(self.n_gen):
                print("Computing generation: ", g)
                start_gen = time.time()
                # Select the offspring
                offspring = self.toolbox.select(pop, self.n_rep)
                offspring = list(map(copy.deepcopy, offspring))

                reproduction_tasks = []

                while (len(offspring) + len(reproduction_tasks)) < self.n_pop:
                    if len(offspring) >= 2:
                        idxs = random.sample(range(len(offspring)), 2)
                        if random.random() < self.cxpb:
                            reproduction_tasks.append(("mate", offspring[idxs[0]], offspring[idxs[1]], self.container_filler))
                        else:
                            idx = idxs[random.randint(0, 1)]
                            reproduction_tasks.append(("mutate", offspring[idx], None, self.container_filler))
                    else:
                        reproduction_tasks.append(("mutate", offspring[0], None, self.container_filler))

                if reproduction_tasks:
                    new_states = list(executor.map(reproduce_worker, reproduction_tasks))

                    # Set fitness and add it to the offspring
                    for state in new_states:
                        child = creator.Individual(
                            container=state.get_container(),
                            warehouse=state.get_warehouse()
                        )

                        child.fitness.values = self.evaluate(child)
                        offspring.append(child)
                # Replacement
                pop[:] = offspring

                end_gen = time.time()
                duration_gen = end_gen - start_gen

                fr_values = [ind.get_filling_rate() for ind in pop]
                pr_values = [ind.get_penalty_rate() for ind in pop]
                vr_values = [ind.get_packed_value_rate() for ind in pop]
    
                best_ind = tools.selBest(pop, 1)[0]
    
                # Update the statistics
                record = self.stats.compile(pop)
                self.logbook.record(
                        gen=g,
                        nevals=len(pop),
                        time_gen=duration_gen,
                        best_fitness=best_ind.fitness.values[0],
                        avg_fitness=record["avg"],
                        best_fr=best_ind.container.get_filling_rate(),
                        avg_fr=float(np.mean(fr_values)),
                        best_vr=best_ind.container.get_packed_value_rate(),
                        avg_vr=float(np.mean(vr_values)),
                        best_pr=best_ind.warehouse.get_penalty_rate(),
                        avg_pr=float(np.mean(pr_values)),
                        **record
                    )
    
                df_log = pd.DataFrame(self.logbook)
            
        return tools.selBest(pop, 1)[0], df_log