# CZ3005 / SC3000 Lab Assignment 1 — Task Outputs

This report covers:
- **Part 1, Task 3**: A\* search to find the shortest-distance path from node **1** to node **50** while respecting an **energy budget 287932**. fileciteturn1file8L37-L42
- **Part 2, Task 1**: Solve the deterministic 5×5 Grid World MDP using **Value Iteration** and **Policy Iteration**, with **γ = 0.9**. fileciteturn1file9L54-L58

---

## Part 1 — Task 3: A\* with an energy budget

### Problem model
- Graph given as adjacency list `G[v]`. fileciteturn1file0L3-L4
- Node coordinates `Coord[v] = (X, Y)`. fileciteturn1file0L5-L6
- Edge distance `Dist["v,w"]`. fileciteturn1file0L7-L8
- Edge energy cost `Cost["v,w"]`. fileciteturn1file0L9-L10

Goal: minimize total **distance** subject to total **energy ≤ 287932**. fileciteturn1file8L11-L16

### State space and objective
Because energy is a hard constraint, we search in an *expanded* state space:
- State: **(node, energy_spent)**
- Path cost to minimize: **g = total_distance_so_far**
- Feasibility: keep only states with **energy_spent ≤ 287932**

### Heuristic design (admissible)
We use the straight-line distance from current node to the goal computed from `Coord` using the Haversine formula (meters).  
On road networks, straight-line distance is a **lower bound** on route distance, so this is an admissible A\* heuristic for the distance objective.

### Pruning to control the blow-up
Many (node, energy) states exist. We keep a Pareto frontier per node on:
- (energy_spent, distance_so_far)

A candidate state is skipped if it’s dominated by an existing one (≤ energy and ≤ distance).

### Output (required format)
**Shortest path:** 1->1363->1358->1357->1356->1276->1273->1277->1269->1267->1268->1284->1283->1282->1255->1253->1260->1259->1249->1246->963->964->962->1002->952->1000->998->994->995->996->987->988->979->980->969->977->989->990->991->2465->2466->2384->2382->2385->2379->2380->2445->2444->2405->2406->2398->2395->2397->2142->2141->2125->2126->2082->2080->2071->1979->1975->1967->1966->1974->1973->1971->1970->1948->1937->1939->1935->1931->1934->1673->1675->1674->1837->1671->1828->1825->1817->1815->1634->1814->1813->1632->1631->1742->1741->1740->1739->1591->1689->1585->1584->1688->1579->1679->1677->104->5680->5418->5431->5425->5424->5422->5413->5412->5411->66->5392->5391->5388->5291->5278->5289->5290->5283->5284->5280->50
- **Shortest distance:** 150335.55441905273
- **Total energy cost:** 259087

Diagnostics:
- expanded: 29111
- generated: 29683
- max open size: 661
- runtime (s): 0.284
- instance load time (s): 3.350

(Formatting requirement: fileciteturn1file9L2-L6)

---

## Part 2 — Task 1: Grid World planning (deterministic)

### Environment
- Grid size: 5×5; states are (x, y) with x,y∈{0..4}. fileciteturn1file9L20-L23
- Start: (0,0); Goal: (4,4); terminal at goal. fileciteturn1file9L23-L27
- Roadblocks: (2,1) and (2,3); cannot enter. fileciteturn1file9L28-L31
- Actions: Up, Down, Left, Right; invalid move ⇒ stay. fileciteturn1file9L32-L33
- Reward: step cost −1; reaching goal gives +10 and ends. fileciteturn1file9L35-L37
- Discount: γ = 0.9 and **deterministic** dynamics for Task 1. fileciteturn1file9L54-L55

### Value Iteration
Bellman optimality backup:
V(s) ← max_a [ R(s,a,s') + γ V(s') ]

Converges when max|ΔV| < θ.

### Policy Iteration
1) Policy evaluation: solve V^π for current policy π by iterative updates.  
2) Policy improvement: π(s) ← argmax_a [ R + γ V(s') ]  
Repeat until policy is stable.

### Results
**Value Iteration policy (arrows; X=roadblock, S=start, G=goal):**
```
→ | → | → | → | G
↑ | ↑ | X | ↑ | ↑
↑ | ↑ | → | ↑ | ↑
↑ | ↑ | X | ↑ | ↑
S↑ | ↑ | → | ↑ | ↑
```

**Policy Iteration policy:**
```
→ | → | → | → | G
↑ | ↑ | X | ↑ | ↑
↑ | ↑ | → | ↑ | ↑
↑ | ↑ | X | ↑ | ↑
S↑ | ↑ | → | ↑ | ↑
```

Policy match check: **True**

---

## Figures
The notebook execution produced:
- A\* path plot (lon/lat) for Part 1 Task 3
- A\* open-list size trace
- Value Iteration convergence (log scale)
- Policy Iteration change-count trace
- Value heatmaps for VI and PI
