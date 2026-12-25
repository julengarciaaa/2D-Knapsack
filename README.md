# 2D-Knapsack

A Python research framework for the two-dimensional knapsack problem with demand constraints. It packs rectangular pieces into a single rectangular container, allowing 90° rotations and preventing overlaps. Each solution is scored on the area it covers and the value of the pieces it packs, with a penalty for unmet minimum demand.

## Getting started

For setup instructions and guided examples, see the [tutorial notebook](2D_Knapsack_Tutorial.ipynb).

## How it works

1. Layer filling. A layer is a strip that spans the width of the container. The first piece placed determines its length. `LayerFillerGreedy` chooses one feasible placement at each step. `LayerFillerRTS` explores multiple placements through random tree search (RTS).
2. Container filling. `ContainerFillerRTS` explores combinations of layers arranged along the length of the container. `ParallelisedContainerFiller` distributes the search across processes.
3. Evolutionary search. `SolverRTS` uses a container filler to generate and complete solutions. It returns the best packing found and a log of metrics for each generation. `ParallelisedSolver` distributes operations on the population across processes.

## Repository structure

| Contents | Path |
| --- | --- |
| Pieces, placements, layers, containers, and inventory | [`src/model/`](src/model/) |
| Search states and packing metrics | [`src/states/`](src/states/) |
| Packing heuristics and sequential and parallel solvers | [`src/algorithms/`](src/algorithms/) |
| JSON benchmark instances from Beasley, Jakobs, LC, Hopper, and Fayard | [`src/data/`](src/data/) |
| Instance loaders and plots of layers and containers | [`src/utils/`](src/utils/), [`src/visuals/`](src/visuals/) |
| Experiment scripts for comparing strategies and measuring parallel performance | [`src/tests/algorithms/`](src/tests/algorithms/) |

The loader reads the container dimensions from the first entry in `Objects` and the inventory from `Items`. Each piece type has `Length`, `Height`, `Value`, `Demand`, and `DemandMax` fields. `Demand` is the minimum required quantity. A null `DemandMax` allows an unlimited quantity of that piece type.

## Research reports

- The preliminary study explains how the problem was derived from floor planning and how the first evolutionary algorithm was designed. [Preliminary study (PDF)](reports/preliminary_study.pdf)
- The bachelor's thesis describes the architecture, the packing heuristics, and the evaluation of the parallel implementations. [Bachelor's thesis (PDF)](reports/bachelor_thesis.pdf)
