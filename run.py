"""Uso: python run.py instances/n10.json [--alg bb|geo|sa] [--seed 0] [--time-limit 60]"""
import argparse, time
from common.problem import load
from exact_bb import solver as bb
from geo_heuristic import solver as geo
from metaheuristic import solver as sa

ap = argparse.ArgumentParser(description="Rutas multiobjetivo de drones")
ap.add_argument("instance")
ap.add_argument("--alg", choices=["bb", "geo", "sa"], default="sa")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--time-limit", type=float, default=60)
a = ap.parse_args()
p = load(a.instance)
t = time.perf_counter()
if a.alg == "bb":
    archive, info = bb.solve(p, time_limit=a.time_limit)
    print("frente exacto" if info["complete"] else "límite de tiempo: frente NO garantizado")
else:
    archive, _ = {"geo": geo, "sa": sa}[a.alg].solve(p, seed=a.seed)
print(f"{len(archive.items)} soluciones en {time.perf_counter()-t:.2f} s")
for (d, r, k), route in sorted(archive.items):
    print(f"dist={d:7.2f}  riesgo={r:7.2f}  recargas={k}  ruta={route}")
