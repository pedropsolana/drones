"""Generador reproducible de instancias (ciudad de 10x10 km)."""
import json, math, random
from .geometry import inside
from .problem import Problem

def make(n, seed, n_stations=5, n_zones=4):
    rng = random.Random(seed)
    zones = []
    for cx, cy in [(3, 3), (7, 3.5), (3.5, 7), (7, 7)][:n_zones]:
        k = rng.randint(4, 6); r = rng.uniform(0.6, 1.1)
        zones.append([[round(cx+r*math.cos(2*math.pi*i/k), 3), round(cy+r*math.sin(2*math.pi*i/k), 3)]
                      for i in range(k)])
    def free():
        while True:
            q = [round(rng.uniform(0.3, 9.7), 3), round(rng.uniform(0.3, 9.7), 3)]
            if not any(inside(q, z) or any(math.dist(q, v) < 0.25 for v in z) for z in zones):
                return q
    return {
        "hub": [5.0, 5.0],
        "destinations": [free() for _ in range(n)],
        "stations": [[1.8, 5.0], [8.2, 5.0], [5.0, 1.8], [5.0, 8.2], [5.2, 4.6]][:n_stations],
        "no_fly": zones,
        "risk_zones": [[round(rng.uniform(1, 9), 2), round(rng.uniform(1, 9), 2),
                        round(rng.uniform(0.6, 1.4), 2), round(rng.uniform(0.5, 1.5), 2)] for _ in range(5)],
        "wind": [0.15, 0.05],
        "battery": 14.0,
        "seed": seed,
    }

if __name__ == "__main__":
    for n in (10, 15, 20, 25):
        data = make(n, 100+n)
        Problem(data)   # valida alcanzabilidad
        with open(f"instances/n{n}.json", "w") as f:
            json.dump(data, f)
