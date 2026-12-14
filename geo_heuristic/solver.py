"""Heurística geométrica: caminos por visibilidad + barrido angular / vecino más cercano + 2-opt."""
import math
from common.pareto import Archive

def cost_matrix(p, lam):
    """Coste escalar lam*distancia + (1-lam)*riesgo, ambos normalizados por su media."""
    md = sum(p.min_d.values())/len(p.min_d); mr = sum(p.min_r.values())/len(p.min_r)
    return {k: lam*p.min_d[k]/md + (1-lam)*p.min_r[k]/mr for k in p.min_d}

def tour_cost(c, perm):
    path = [0, *perm, 0]
    return sum(c.get((a, b), 1e9) for a, b in zip(path, path[1:]))

def two_opt(c, perm):
    best, improved = tour_cost(c, perm), True
    while improved:
        improved = False
        for i in range(len(perm)-1):
            for j in range(i+2, len(perm)+1):
                new = perm[:i] + perm[i:j][::-1] + perm[j:]
                v = tour_cost(c, new)
                if v < best-1e-9:
                    perm, best, improved = new, v, True
    return perm

def nearest_neighbour(p, c):
    left, cur, perm = set(range(1, p.n+1)), 0, []
    while left:
        cur = min(left, key=lambda j: (c.get((cur, j), 1e9), j))
        left.remove(cur); perm.append(cur)
    return perm

def sweep(p):
    hx, hy = p.points[0]
    return sorted(range(1, p.n+1), key=lambda i: math.atan2(p.points[i][1]-hy, p.points[i][0]-hx))

def solve(p, seed=0, weights=11):
    """Determinista: seed se ignora (misma interfaz que los demás)."""
    archive, tours = Archive(), []
    for k in range(weights):
        c = cost_matrix(p, k/(weights-1))
        for init in (nearest_neighbour(p, c), sweep(p)):
            perm = two_opt(c, init)
            tours.append(perm)
            archive.add_tour(p, perm, p.evaluate(perm))
    return archive, {"tours": tours}
