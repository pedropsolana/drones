"""Modelo del problema: grafo dirigido ponderado, batería y decodificación de permutaciones."""
import json, math
from .geometry import visibility_paths

class Problem:
    """Nodos: 0 = hub, 1..n = destinos, n+1.. = estaciones de recarga."""

    def __init__(self, data):
        self.data = data
        self.n = len(data["destinations"])
        self.points = [tuple(p) for p in [data["hub"], *data["destinations"], *data["stations"]]]
        self.stations = range(self.n+1, len(self.points))
        self.capacity = data["battery"]
        self.paths = visibility_paths(self.points, [[tuple(v) for v in z] for z in data["no_fly"]])
        self.w = {k: self._weights(p) for k, p in self.paths.items()}
        self.options = {(i, j): self._options(i, j)
                        for i in range(self.n+1) for j in range(self.n+1) if i != j}
        # Cotas inferiores por arco (mejor opción en cada objetivo por separado)
        self.min_d = {k: min(o[0] for o in v) for k, v in self.options.items() if v}
        self.min_r = {k: min(o[1] for o in v) for k, v in self.options.items() if v}

    def _weights(self, path):
        """w = (distancia km, riesgo, consumo). El viento hace el grafo asimétrico."""
        wx, wy = self.data["wind"]
        dist = risk = cons = 0.0
        for a, b in zip(path, path[1:]):
            L = math.dist(a, b)
            steps = max(1, int(L/0.1))
            for s in range(steps):   # integral del riesgo (regla del punto medio)
                t = (s+0.5)/steps
                x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
                density = 0.05 + sum(h*math.exp(-((x-cx)**2+(y-cy)**2)/(2*sg*sg))
                                     for cx, cy, sg, h in self.data["risk_zones"])
                risk += density*L/steps
            dist += L
            cons += L - ((b[0]-a[0])*wx + (b[1]-a[1])*wy)
        return dist, risk, cons

    def _options(self, i, j):
        """Formas de ir de i a j: (dist, riesgo, recargas, consumo_hasta_recarga, consumo_tras, estación)."""
        opts = []
        d, r, c = self.w[i, j]
        if c <= self.capacity:
            opts.append((d, r, 0, c, None, None))
        for s in self.stations:
            d1, r1, c1 = self.w[i, s]; d2, r2, c2 = self.w[s, j]
            if c1 <= self.capacity and c2 <= self.capacity:
                opts.append((d1+d2, r1+r2, 1, c1, c2, s))
        return opts

    def extend(self, labels, i, j):
        """Propaga etiquetas (dist, riesgo, recargas, batería, padre, estación) por el arco i->j."""
        cand = []
        for lab in labels:
            d, r, k, b = lab[:4]
            for od, orr, ok, c1, c2, s in self.options[i, j]:
                if c1 <= b + 1e-9:
                    nb = b-c1 if ok == 0 else self.capacity-c2
                    cand.append((d+od, r+orr, k+ok, nb, lab, s))
        cand.sort(key=lambda x: (x[0], x[1], x[2], -x[3]))
        out = []
        for c in cand:   # filtro de dominancia en 4D (más batería es mejor)
            if not any(o[1] <= c[1] and o[2] <= c[2] and o[3] >= c[3] for o in out):
                out.append(c)
        return out

    def start(self):
        return [(0.0, 0.0, 0, self.capacity, None, None)]

    def evaluate(self, perm, cap=12):
        """Soluciones (dist, riesgo, recargas) del circuito hub->perm->hub.

        cap limita las etiquetas por nodo (aproximación usada por las heurísticas)."""
        labels, prev = self.start(), 0
        for j in [*perm, 0]:
            labels = self.extend(labels, prev, j)
            if cap and len(labels) > cap:
                step = (len(labels)-1)/(cap-1)
                labels = [labels[round(t*step)] for t in range(cap)]
            if not labels:
                return []
            prev = j
        return labels

    def route(self, perm, label):
        """Reconstruye la secuencia completa de nodos, incluidas las recargas."""
        used = []
        while label[4] is not None:
            used.append(label[5]); label = label[4]
        seq = [0]
        for j, s in zip([*perm, 0], reversed(used)):
            if s is not None:
                seq.append(s)
            seq.append(j)
        return seq

def load(path):
    with open(path) as f:
        return Problem(json.load(f))
