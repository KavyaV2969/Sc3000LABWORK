
import json, math, heapq, time, os
from collections import defaultdict
import numpy as np


# Part 1: A* with energy budget

START, GOAL = "1", "50"
BUDGET = 287_932

def load_json(path):
    with open(path, "r") as f:
        return json.load(f)

def coord_to_deg(coord_pair):
    x_micro, y_micro = coord_pair
    return (x_micro / 1e6, y_micro / 1e6)  # (lon, lat)

def haversine_m(lon1, lat1, lon2, lat2):
    R = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dl/2)**2
    return 2 * R * math.asin(math.sqrt(a))

def edge_key(u: str, v: str) -> str:
    return f"{u},{v}"

def pareto_insert(frontier_list, e_new, g_new):
    for e, g in frontier_list:
        if e <= e_new and g <= g_new:
            return False, frontier_list
    
    new_list = [(e, g) for (e, g) in frontier_list if not (e >= e_new and g >= g_new)]
    new_list.append((e_new, g_new))
    return True, new_list

def astar_energy_budget(G, Dist, Cost, Coord, start, goal, budget):
    goal_lon, goal_lat = coord_to_deg(Coord[goal])
    def h(node: str) -> float:
        lon, lat = coord_to_deg(Coord[node])
        return haversine_m(lon, lat, goal_lon, goal_lat)

    t_start = time.time()
    pq = []
    heapq.heappush(pq, (h(start), 0.0, 0, start))

    parent = {} 
    best_exact = {}
    pareto = defaultdict(list)

    best_exact[(start, 0)] = 0.0
    _, pareto[start] = pareto_insert(pareto[start], 0, 0.0)

    expanded = 0
    generated = 1
    max_open = 1

    while pq:
        max_open = max(max_open, len(pq))
        f, g, e, u = heapq.heappop(pq)

        if best_exact.get((u, e), float("inf")) != g:
            continue

        expanded += 1
        if u == goal:

            path = [u]
            cur = (u, e)
            while cur in parent:
                prev = parent[cur]
                path.append(prev[0])
                cur = prev
            path.reverse()


            total_dist = 0.0
            total_cost = 0
            for a, b in zip(path, path[1:]):
                total_dist += float(Dist[edge_key(a, b)])
                total_cost += int(Cost[edge_key(a, b)])

            return {
                "path": path,
                "distance": total_dist,
                "energy": total_cost,
                "expanded": expanded,
                "generated": generated,
                "max_open": max_open,
                "runtime_s": time.time() - t_start
            }

        for v in G.get(u, []):
            k = edge_key(u, v)
            if k not in Dist or k not in Cost:
                continue
            de = int(Cost[k])
            if e + de > budget:
                continue
            dg = float(Dist[k])
            e2 = e + de
            g2 = g + dg

            inserted, new_front = pareto_insert(pareto[v], e2, g2)
            if not inserted:
                continue
            pareto[v] = new_front

            old = best_exact.get((v, e2), float("inf"))
            if g2 < old:
                best_exact[(v, e2)] = g2
                parent[(v, e2)] = (u, e)
                heapq.heappush(pq, (g2 + h(v), g2, e2, v))
                generated += 1

    return {
        "path": None,
        "distance": float("inf"),
        "energy": float("inf"),
        "expanded": expanded,
        "generated": generated,
        "max_open": max_open,
        "runtime_s": time.time() - t_start
    }


# Part 2: Deterministic Gridworld planning

GRID_N = 5
START_S = (0, 0)
GOAL_S = (4, 4)
ROADBLOCKS = {(2, 1), (2, 3)}
ACTIONS = ["U", "D", "L", "R"]
GAMMA = 0.9

def in_bounds(x, y):
    return 0 <= x < GRID_N and 0 <= y < GRID_N

def step(s, a):
    if s == GOAL_S:
        return GOAL_S, 0.0, True

    x, y = s
    nx, ny = x, y

    if a == "U": ny += 1
    elif a == "D": ny -= 1
    elif a == "L": nx -= 1
    elif a == "R": nx += 1

    if not in_bounds(nx, ny) or (nx, ny) in ROADBLOCKS:
        nx, ny = x, y

    ns = (nx, ny)
    done = (ns == GOAL_S)

    reward = 9.0 if done else -1.0
    return ns, reward, done

STATES = [(x, y) for x in range(GRID_N) for y in range(GRID_N) if (x, y) not in ROADBLOCKS]

def value_iteration(theta=1e-8, max_iters=10_000):
    V = {s: 0.0 for s in STATES}
    for _ in range(max_iters):
        delta = 0.0
        for s in STATES:
            if s == GOAL_S:
                continue
            v_old = V[s]
            V[s] = max(step(s, a)[1] + (0.0 if step(s, a)[2] else GAMMA * V[step(s, a)[0]]) for a in ACTIONS)
            delta = max(delta, abs(v_old - V[s]))
        if delta < theta:
            break

    Pi = {}
    for s in STATES:
        if s == GOAL_S:
            Pi[s] = "·"
            continue
        best_a, best_q = None, -1e100
        for a in ACTIONS:
            ns, r, done = step(s, a)
            q = r + (0.0 if done else GAMMA * V[ns])
            if q > best_q:
                best_q, best_a = q, a
        Pi[s] = best_a
    return V, Pi

def policy_evaluation(Pi, theta=1e-10, max_iters=10_000):
    V = {s: 0.0 for s in STATES}
    for _ in range(max_iters):
        delta = 0.0
        for s in STATES:
            if s == GOAL_S:
                continue
            v_old = V[s]
            a = Pi[s]
            ns, r, done = step(s, a)
            V[s] = r + (0.0 if done else GAMMA * V[ns])
            delta = max(delta, abs(v_old - V[s]))
        if delta < theta:
            break
    return V

def policy_iteration(max_outer=1_000):
    Pi = {s: "U" for s in STATES}
    Pi[GOAL_S] = "·"
    for _ in range(max_outer):
        V = policy_evaluation(Pi)
        stable = True
        for s in STATES:
            if s == GOAL_S:
                continue
            old = Pi[s]
            best_a, best_q = None, -1e100
            for a in ACTIONS:
                ns, r, done = step(s, a)
                q = r + (0.0 if done else GAMMA * V[ns])
                if q > best_q:
                    best_q, best_a = q, a
            Pi[s] = best_a
            if best_a != old:
                stable = False
        if stable:
            return V, Pi
    return V, Pi

def fmt_policy(Pi):
    arrow = {"U":"↑","D":"↓","L":"←","R":"→","·":"·"}
    lines = []
    for y in reversed(range(GRID_N)):
        row = []
        for x in range(GRID_N):
            s = (x,y)
            if s in ROADBLOCKS:
                row.append(" X ")
            elif s == GOAL_S:
                row.append(" G ")
            elif s == START_S:
                row.append(" S ")
            else:
                row.append(f" {arrow[Pi.get(s,'·')]} ")
        lines.append("".join(row))
    return "\n".join(lines)

def main():
    G = load_json("G.json")
    Coord = load_json("Coord.json")
    Dist = load_json("Dist.json")
    Cost = load_json("Cost.json")

    # Part 1 Task 3
    res = astar_energy_budget(G, Dist, Cost, Coord, START, GOAL, BUDGET)
    print("=== Part 1 Task 3 (A* with energy budget) ===")
    if res["path"] is None:
        print("No feasible path found within budget.")
    else:
        print("Shortest path:", "->".join(res["path"]))
        print("Shortest distance:", res["distance"])
        print("Total energy cost:", res["energy"])
    print(f"(expanded={res['expanded']}, generated={res['generated']}, max_open={res['max_open']}, time={res['runtime_s']:.3f}s)")

    # Part 2 Task 1
    V1, P1 = value_iteration()
    V2, P2 = policy_iteration()
    print("\n=== Part 2 Task 1 (Gridworld planning) ===")
    print("Value Iteration policy:\n", fmt_policy(P1))
    print("\nPolicy Iteration policy:\n", fmt_policy(P2))

    same = all(P1[s] == P2[s] for s in STATES)
    print("\nPolicies match:", same)

if __name__ == "__main__":
    main()
