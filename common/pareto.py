"""Archivo de Pareto (minimización) y métricas de calidad."""
import math

def dominates(a, b):
    """a domina débilmente a b."""
    return a[0] <= b[0] and a[1] <= b[1] and a[2] <= b[2]

class Archive:
    def __init__(self):
        self.items = []   # [(objetivos, ruta)]

    def covered(self, obj):
        return any(dominates(o, obj) for o, _ in self.items)

    def add(self, obj, route_fn):
        if self.covered(obj):
            return False
        self.items = [(o, r) for o, r in self.items if not dominates(obj, o)]
        self.items.append((obj, route_fn()))
        return True

    def add_tour(self, problem, perm, labels):
        for lab in labels:
            self.add(lab[:3], lambda: problem.route(perm, lab))

    def front(self):
        return sorted(o for o, _ in self.items)

def _area(points, ref):
    """Hipervolumen 2D."""
    area, best = 0.0, ref[1]
    for x, y in sorted(points):
        if x < ref[0] and y < best:
            area += (ref[0]-x)*(best-y); best = y
    return area

def hypervolume(front, ref):
    """Hipervolumen 3D exacto por rebanadas en el tercer objetivo."""
    zs = sorted({p[2] for p in front if p[2] < ref[2]}) + [ref[2]]
    return sum(_area([p[:2] for p in front if p[2] <= z], ref)*(nxt-z) for z, nxt in zip(zs, zs[1:]))

def normalize(front, lo, hi):
    return [tuple((v-l)/(h-l) if h > l else 0.0 for v, l, h in zip(p, lo, hi)) for p in front]

def diversity(front):
    """Distancia euclídea media entre pares de soluciones (objetivos normalizados)."""
    d = [math.dist(a, b) for i, a in enumerate(front) for b in front[i+1:]]
    return sum(d)/len(d) if d else 0.0
