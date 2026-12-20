 Maze Solver
\
## 🌐 Project Website

## 📌 Overview
 Maze Solver is an Artificial Intelligence project that uses intelligent search algorithms to solve maze problems.

The project simulates an intelligent agent that navigates through a 2D grid environment to find a path from a starting position to a goal position while avoiding obstacles.

The project provides maze generation, manual maze creation, pathfinding visualization, and algorithm performance comparison.

## 🎯 Problem Definition
The problem is to find a valid path from a start cell to a goal cell in a grid-based maze.

Each cell is either an open cell or a wall. The agent can move in four directions:
- Up
- Down
- Left
- Right

The objective is to reach the goal with the lowest path cost while minimizing the number of expanded nodes and execution time.

## 🧠 Methodology
The project follows an intelligent agent approach based on state-space search.

The agent:
1. Observes the current maze environment.
2. Identifies the starting and goal positions.
3. Explores possible states using search algorithms.
4. Finds a path to the goal.
5. Visualizes the search process and final path.
6. Compares algorithm performance.

## ⚙️ Algorithms
Four search algorithms are included in the project:

| Algorithm | Type |
|---|---|
| Breadth-First Search (BFS) | Uninformed Search |
| A* Search | Informed Search |
| Iterative Deepening A* (IDA*) | Informed, Memory-Bounded Search |
| Hill Climbing | Local Search |

### Algorithm Characteristics
- **BFS:** Explores nodes level by level and guarantees the shortest path for equal step costs.
- **A*:** Uses the cost function f(n) = g(n) + h(n) to find an optimal path.
- **IDA*:** Combines heuristic search with iterative deepening to reduce memory usage.
- **Hill Climbing:** Selects the neighbor that appears closest to the goal but can get stuck in local minima.

## 💻 Implementation
The project includes a Python application and an interactive website.

### Python Application
Developed using Python and Tkinter.

Features:
- Random maze generation.
- Manual maze creation.
- Start and goal position selection.
- Search visualization.
- Path cost and expanded nodes measurement.

### Interactive Website
Provides an interactive environment for exploring and comparing the four search algorithms.

## 📊 Experimental Results

### Python Application
Experiments were performed on 50 random mazes of size 21×31. A total of 29 mazes were solvable.

| Metric | BFS | A* |
|---|---:|---:|
| Average Path Cost | 47.4 | 47.4 |
| Average Expanded Nodes | 389.3 | 224.9 |
| Average Time (ms) | 0.307 | 0.325 |

A* expanded approximately 42% fewer nodes than BFS.



| Algorithm | 11×11 | 21×21 | 31×31 | 41×41 |
|---|---:|---:|---:|---:|
| BFS | 50 | 170 | 351 | 523 |
| A* | 35 | 113 | 261 | 399 |
| IDA* | 103 | 9,801 | 41,913 | 71,074 |
| Hill Climbing | 14/50 solved | 1/50 solved | 0/50 solved | 0/50 solved |

Values represent average expanded nodes, except Hill Climbing, which represents solved mazes out of 50.

## 💡 Discussion
- BFS and A* consistently find optimal paths.
- A* generally expands fewer nodes than BFS.
- IDA* reduces memory usage but performs repeated searches.
- Hill Climbing is fast but may get stuck in local minima.

## 🏁 Conclusion
The project demonstrates how different Artificial Intelligence search algorithms solve pathfinding problems.

Experimental results show that A* provides an effective balance between path optimality and search efficiency, while IDA* offers a memory-efficient alternative.

Hill Climbing demonstrates the limitations of local search when navigating complex environments.

