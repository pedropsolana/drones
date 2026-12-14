"""Experimentos en dos fases.

  python experiments.py run <N> <alg>   -> 5 réplicas + memoria pico, guarda results/raw_<alg>_<N>.json
  python experiments.py report          -> métricas (hipervolumen, diversidad) y gráficas
`make experiments` ejecuta todo."""
import json, os, statistics as st, sys, time, tracemalloc
from common.problem import load
from common.pareto import hypervolume, normalize, diversity
from exact_bb import solver as bb
from geo_heuristic import solver as geo
from metaheuristic import solver as sa

LIMIT = 30.0
ALGS = {"bb": lambda p, s: bb.solve(p, time_limit=LIMIT), "geo": geo.solve, "sa": sa.solve}
NS = (10, 15, 20, 25)
LABELS = {"bb": "Branch-and-Bound", "geo": "Geométrica", "sa": "Simulated annealing"}

def run(n, name):
    p, fn, reps = load(f"instances/n{n}.json"), ALGS[name], []
    for seed in range(5):
        t = time.perf_counter(); arch, info = fn(p, seed)
        reps.append({"time": time.perf_counter()-t, "front": arch.front(),
                     "complete": info.get("complete"), "nodes": info.get("nodes")})
        print(n, name, seed, round(reps[-1]["time"], 2), len(reps[-1]["front"]), flush=True)
    tracemalloc.start(); fn(p, 0); peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    json.dump({"reps": reps, "mem": peak/2**20}, open(f"results/raw_{name}_{n}.json", "w"))

def report():
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = {}
    for n in NS:
        raw = {a: json.load(open(f"results/raw_{a}_{n}.json")) for a in ALGS}
        union = [q for r in raw.values() for rep in r["reps"] for q in rep["front"]]
        lo = [min(q[k] for q in union) for k in range(3)]; hi = [max(q[k] for q in union) for k in range(3)]
        for a, r in raw.items():
            fr = [normalize(rep["front"], lo, hi) for rep in r["reps"]]
            hv = [hypervolume(f, (1.1,)*3)/1.1**3 for f in fr]
            res[f"{a}_{n}"] = dict(time=st.mean(x["time"] for x in r["reps"]), time_sd=st.stdev(x["time"] for x in r["reps"]),
                                   mem=r["mem"], hv=st.mean(hv), hv_sd=st.stdev(hv), div=st.mean(diversity(f) for f in fr),
                                   size=st.mean(len(f) for f in fr), complete=r["reps"][0]["complete"],
                                   nodes=r["reps"][0]["nodes"], front=r["reps"][0]["front"])
    json.dump(res, open("results/results.json", "w"), indent=1)
    for key, title, log in (("time", "Tiempo medio (s)", True), ("hv", "Hipervolumen normalizado", False),
                            ("div", "Diversidad (distancia media)", False), ("mem", "Memoria pico (MiB)", True)):
        plt.figure(figsize=(6, 3.5))
        for a in ALGS:
            plt.plot(NS, [res[f"{a}_{n}"][key] for n in NS], marker="o", label=LABELS[a])
        if log: plt.yscale("log")
        plt.xlabel("N"); plt.ylabel(title); plt.xticks(NS); plt.legend(); plt.tight_layout()
        plt.savefig(f"results/{key}.png", dpi=150); plt.close()
    for n in NS:
        plt.figure(figsize=(6, 4))
        for a, m in zip(ALGS, "o^x"):
            f = res[f"{a}_{n}"]["front"]
            plt.scatter([q[0] for q in f], [q[1] for q in f], marker=m, label=LABELS[a])
        plt.xlabel("Distancia (km)"); plt.ylabel("Riesgo"); plt.title(f"Frente de Pareto, N={n}")
        plt.legend(); plt.tight_layout(); plt.savefig(f"results/pareto_n{n}.png", dpi=150); plt.close()

if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), sys.argv[3])
    else:
        report()
