# Sudoku CSP Solver (AC‑3 + Backtracking)

Constraint‑based Sudoku solver using **AC‑3 (arc consistency)** + **backtracking search** with a **pygame GUI** and detailed reasoning logs.

---

## Project Overview

This repository implements a Sudoku solver based on **Constraint Satisfaction Problems (CSP)**.
Each cell is modeled as a variable with a domain `{1..9}`, and constraints enforce uniqueness across rows, columns, and 3×3 subgrids.

The solver combines:
- **AC‑3** for constraint propagation (domain pruning)
- **Backtracking search** to resolve remaining ambiguity
- **MRV + LCV + Forward Checking** to reduce branching and detect failures early

The full AC‑3 reasoning process is written to log files for traceability.

---

## Sudoku as a CSP

- **Variables:** each cell in the 9×9 grid  
- **Domains:** possible digits `1..9` for each cell  
- **Constraints:** no repeated digit in any row, column, or 3×3 subgrid  

Arc consistency operates over arcs between related cells, and repeatedly applies `revise(Xi, Xj)` to remove unsupported values.

---

## What's Implemented

### AC‑3 (Arc Consistency)
- Revises arcs and prunes domains when constraints are violated
- Logs each revision step (domains before/after, removed values, singleton assignments)
- Produces a final summary: total revisions and total pruned values

### Backtracking Search (with heuristics)
- **MRV (Minimum Remaining Values):** selects the next cell with the smallest domain
- **LCV (Least Constraining Value):** orders values by how little they restrict neighbors
- **Forward Checking:** runs localized propagation after each assignment

---

## Logs & Traceability

The solver generates:
- `ac3_log.txt` — detailed AC‑3 trace (arcs revised + domain changes)
- `ac3_summary.txt` — compact summary per arc + final statistics

Example summary from a sample run:
- Total revisions: 270  
- Total values pruned: 270

---

## Performance Snapshot (Sample Runs)

The report includes sample runs across difficulty levels with timing and AC‑3 statistics:

| Difficulty | Solve Time (s) | Total Revisions | Total Values Pruned |
|------------|---------------:|----------------:|--------------------:|
| Easy       | 0.0101         | 344             | 344 |
| Medium     | 0.0110         | 296             | 296 |
| Hard       | 0.0116         | 408             | 408 |

Note: timings may vary depending on the board and environment. Revisions/pruning counts reflect solver behavior more reliably than raw runtime.

---

## Example Figures

Figure — GUI solving an **Easy** puzzle (before/after + AC‑3 summary).  
![Easy Run](assets/figures/easy_run.png)

Figure — GUI solving a **Medium** puzzle (before/after + AC‑3 summary).  
![Medium Run](assets/figures/medium_run.png)

Figure — GUI solving a **Hard** puzzle (before/after + AC‑3 summary).  
![Hard Run](assets/figures/hard_run.png)

Tip: you can extract these screenshots from the report and place them under `assets/figures/` using the same names above.

---

## Project Structure

```
.
├── csp.py           # CSP representation + AC‑3 + backtracking (MRV/LCV/FC)
├── gui.py           # pygame GUI (board input + solve trigger)
├── ac3_log.txt      # detailed AC‑3 reasoning trace (generated)
├── ac3_summary.txt  # compact AC‑3 summary (generated)
├── report.pdf       # additional screenshots and experimental notes
└── README.md
```

---

## How to Run

### 1) Install dependencies
```bash
pip install pygame
```

### 2) Run the GUI

```bash
python gui.py
```

---

## Notes

- The solver is designed to be traceable: domain pruning decisions are logged and summarized.
- For reproducible comparisons, prefer node/revision statistics over timing.

---

> This project was implemented as a collaborative exploration of constraint satisfaction and arc consistency.

---

## Author

**Abdelrhman Anwar**  
Data Engineer

📧 **Email:** <abd.ahm.anwar@gmail.com>  
🔗 **LinkedIn:** <https://www.linkedin.com/in/abdelrhman-anwar>

---


