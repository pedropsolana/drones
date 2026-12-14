"""Simulated annealing multiobjetivo con pesos variables y archivo de Pareto."""
import math, random
from geo_heuristic import solver as geo

def neighbour(perm, rng):
    """Movimientos: inversión (2-opt), intercambio o reinserción."""
    new = perm[:]
    i, j = sorted(rng.sample(range(len(new)), 2))
    move = rng.randrange(3)
    if move == 0:
        new[i:j+1] = new[i:j+1][::-1]
    elif move == 1:
        new[i], new[j] = new[j], new[i]
    else:
        new.insert(i, new.pop(j))
    return new

def solve(p, seed=0, weights=8, iters=1500, t0=1.0, t1=0.01):
    rng = random.Random(seed)
    archive, info = geo.solve(p)                       # parte de las soluciones geométricas
    front = archive.front()
    scale = [max(1e-9, sum(o[k] for o in front)/len(front)) for k in range(3)]
    for w in range(weights):
        a = (w+rng.random())/weights                   # distancia frente a riesgo
        g = rng.uniform(0.0, 0.3)                      # peso de las recargas
        def score(labels):
            return min((1-g)*(a*l[0]/scale[0] + (1-a)*l[1]/scale[1]) + g*l[2]/scale[2] for l in labels)
        cur = rng.choice(info["tours"])[:]
        val = score(p.evaluate(cur))
        for it in range(iters):
            temp = t0*(t1/t0)**(it/iters)*0.05         # enfriamiento geométrico
            new = neighbour(cur, rng)
            labels = p.evaluate(new)
            if not labels:
                continue
            v = score(labels)
            archive.add_tour(p, new, labels)
            if v < val or rng.random() < math.exp((val-v)/temp):
                cur, val = new, v
    return archive, {}
