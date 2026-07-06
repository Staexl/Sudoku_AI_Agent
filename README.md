# Sudoku_AI_Agent

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-4B8BBE)
![AI](https://img.shields.io/badge/AI-CSP%20Solver-orange)

> A constraint-satisfaction Sudoku solver with a live GUI. Uses **AC-3 arc consistency** for domain pruning and falls back to **Backtracking DFS** — with real-time visualization of the pruning as it happens.

<!-- Replace with a GIF of the solver running: -->
<!-- ![solver demo](docs/demo.gif) -->

## Highlights

- **AC-3 arc consistency** with real-time domain-pruning visualization
- **Backtracking DFS** fallback when propagation alone can't finish
- **3-difficulty puzzle generator**
- **Interactive player mode** — invalid inputs flash red on constraint violation

## How It Solves

```mermaid
flowchart LR
    P[Puzzle] --> AC3[AC-3 propagation]
    AC3 -->|solved| DONE[Solution]
    AC3 -->|domains reduced,<br/>not solved| DFS[Backtracking DFS]
    DFS --> DONE
    DFS -->|dead end| BT[Backtrack]
    BT --> DFS
```

## Benchmarks

Average solve time by difficulty:

| Difficulty | Solve Time |
|---|---|
| Easy | 0.08 s |
| Medium | 0.11 s |
| Hard | 0.17 s |

```mermaid
xychart-beta
    title "Average Solve Time (seconds)"
    x-axis [Easy, Medium, Hard]
    y-axis "Seconds" 0 --> 0.2
    bar [0.08, 0.11, 0.17]
```

## Run

```bash
python main.py
```

## Tech Stack

`Python` · `Tkinter` · `CSP (AC-3, DFS)`

## License

MIT
