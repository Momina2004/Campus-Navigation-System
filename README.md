# Smart Campus Navigation System

A Python project that compares **Breadth-First Search (BFS)**, **Depth-First Search (DFS)**, and **A\*** for route finding on a weighted campus graph.

Campus locations are represented as nodes, routes are represented as weighted edges, and the algorithms are compared using path depth, nodes visited, total path cost, execution time, and peak memory usage.

## Features

- Weighted graph containing 12 campus locations
- BFS, DFS, and A* implementations
- Scaled Euclidean-distance heuristic for A*
- Small, medium, and large navigation scenarios
- Runtime and peak-memory measurement
- Results exported to CSV
- Campus graph and route visualizations
- Comparison charts for nodes visited and path cost
- Validation for invalid locations and unreachable routes

## Project Structure

```text
Smart-Campus-Navigation/
├── campus_navigation.py
├── Campus_Navigation.ipynb
├── AI_OEL_Report.pdf
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── results.csv
└── screenshots/
    ├── campus_graph.png
    ├── astar_route.png
    ├── nodes_visited_comparison.png
    └── path_cost_comparison.png
```

## Algorithms

| Algorithm | Description |
|---|---|
| BFS | Explores the graph level by level and finds a route with the fewest edges. |
| DFS | Explores one route deeply before backtracking; its result depends on traversal order. |
| A* | Combines accumulated route cost with a heuristic estimate to guide the search. |

## Experimental Scenarios

| Scenario | Start | Goal |
|---|---|---|
| Small Graph | Main Gate | AI Lab |
| Medium Graph | Main Gate | Masjid |
| Large Graph | Main Gate | Hostel |

The scenarios increase both graph size and route complexity. Since their destinations are different, they show algorithm behavior across several navigation situations rather than a controlled graph-size-only experiment.

## Sample A* Result

For navigation from **Main Gate** to **Hostel**, A* selects:

```text
Main Gate -> Parking -> Cafeteria -> Masjid -> Hostel
```

Total path cost:

```text
11
```

![A* route from Main Gate to Hostel](screenshots/astar%20route.png)

## Visualizations

### Campus Graph

![Weighted campus navigation graph](screenshots/campus%20graph.png)

### Nodes Visited

![Nodes visited comparison](screenshots/nodes%20visited%20comparison.png)

### Path Cost

![Path cost comparison](screenshots/path%20cost%20comparison.png)

## Requirements

- Python 3.10 or later
- Packages listed in `requirements.txt`

## Installation

Open a terminal in the project folder and create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Project

```bash
python campus_navigation.py
```

The program will:

1. Run BFS, DFS, and A* on all three scenarios.
2. Print the results in the terminal.
3. Create or update `results.csv`.
4. Save the visualizations in the `screenshots` folder.

The notebook version can be opened in Jupyter Notebook, JupyterLab, VS Code, or Google Colab:

```text
Campus_Navigation.ipynb
```

Execution time and memory values can vary between computers and between runs.

## Main Observation

BFS finds a route with the fewest edges, but it does not necessarily find the lowest weighted cost. DFS is affected by traversal order and can return a longer route. A* uses both route cost and heuristic guidance, making it the most suitable of the three algorithms for this weighted campus navigation project.

## Technologies

- Python
- NetworkX
- Matplotlib
- Pandas

## Author

**Momina Aamir**  
BS Computer Science Student

## License

This project is licensed under the MIT License.
