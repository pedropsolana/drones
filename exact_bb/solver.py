"""Branch-and-Bound multiobjetivo en profundidad con cotas inferiores y dominancia."""
import math, time
from common.pareto import Archive
from geo_heuristic import solver as geo

def solve(p, seed=0, time_limit=60.0):
    """Devuelve el frente exacto si info['complete'] es True; si no, el mejor hallado."""
    archive = Archive()
    for lam in (0.0, 0.5, 1.0):                        # cota inicial: vecino más cercano
        perm = geo.nearest_neighbour(p, geo.cost_matrix(p, lam))
        archive.add_tour(p, perm, p.evaluate(perm))
    inf = math.inf
    nodes = range(p.n+1)
    # Coste mínimo de entrada a cada nodo: cada pendiente y el hub deben recibir un arco
    in_d = [min(p.min_d.get((i, j), inf) for i in nodes if i != j) for j in nodes]
    in_r = [min(p.min_r.get((i, j), inf) for i in nodes if i != j) for j in nodes]
    in_c = [min(p.w[i, j][2] for i in range(len(p.points)) if i != j) for j in nodes]
    order = {i: sorted((j for j in range(1, p.n+1) if (i, j) in p.min_d),
                       key=lambda j: p.min_d[i, j] + p.min_r[i, j]) for i in nodes}
    memo, perm, info = {}, [], {"nodes": 0, "complete": True}
    deadline = time.perf_counter() + time_limit

    def dfs(last, mask, labels, rest_d, rest_r, rest_c):
        info["nodes"] += 1
        if time.perf_counter() > deadline:
            info["complete"] = False
            return
        if len(perm) == p.n:
            if (last, 0) in p.options:
                archive.add_tour(p, perm[:], p.extend(labels, last, 0))
            return
        for j in order[last]:
            bit = 1 << j
            if mask & bit or not info["complete"]:
                continue
            nd, nr, nc = rest_d-in_d[j], rest_r-in_r[j], rest_c-in_c[j]
            alive = []
            for l in p.extend(labels, last, j):
                # recargas mínimas para cubrir la energía restante
                k = l[2] + max(0, math.ceil((nc-l[3])/p.capacity))
                if not archive.covered((l[0]+nd, l[1]+nr, k)):
                    alive.append(l)
            if not alive:
                continue
            seen = memo.setdefault((mask | bit, j), [])
            fresh = [l for l in alive if not any(
                s[0] <= l[0] and s[1] <= l[1] and s[2] <= l[2] and s[3] >= l[3] for s in seen)]
            if not fresh:
                continue
            seen.extend(l[:4] for l in fresh)
            perm.append(j)
            dfs(j, mask | bit, fresh, nd, nr, nc)
            perm.pop()

    dfs(0, 0, p.start(), sum(in_d), sum(in_r), sum(in_c))
    return archive, info
