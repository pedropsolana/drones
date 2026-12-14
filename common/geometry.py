"""Primitivas geométricas (tema 7): orientación, intersección de segmentos y visibilidad."""
import heapq, math

EPS = 1e-9

def orient(a, b, c):
    """Signo del producto vectorial (b-a)x(c-a): 1 izquierda, -1 derecha, 0 colineal."""
    v = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    return 0 if abs(v) < EPS else (1 if v > 0 else -1)

def on_segment(a, b, p):
    """p (colineal con ab) está dentro de la caja del segmento ab."""
    return (min(a[0], b[0])-EPS <= p[0] <= max(a[0], b[0])+EPS and
            min(a[1], b[1])-EPS <= p[1] <= max(a[1], b[1])+EPS)

def segments_intersect(p, q, a, b):
    """Intersección (incluye contactos) de los segmentos pq y ab."""
    o1, o2, o3, o4 = orient(p, q, a), orient(p, q, b), orient(a, b, p), orient(a, b, q)
    if o1*o2 < 0 and o3*o4 < 0:
        return True
    return ((o1 == 0 and on_segment(p, q, a)) or (o2 == 0 and on_segment(p, q, b)) or
            (o3 == 0 and on_segment(a, b, p)) or (o4 == 0 and on_segment(a, b, q)))

def inside(p, poly):
    """Punto dentro del polígono (lanzamiento de rayo)."""
    c = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]):
            if p[0] < a[0] + (p[1]-a[1])*(b[0]-a[0])/(b[1]-a[1]):
                c = not c
    return c

def blocked(p, q, polys):
    """True si pq toca alguna zona no-fly."""
    mid = ((p[0]+q[0])/2, (p[1]+q[1])/2)
    for poly in polys:
        if inside(mid, poly):
            return True
        if any(segments_intersect(p, q, a, b) for a, b in zip(poly, poly[1:] + poly[:1])):
            return True
    return False

def inflate(poly, margin=0.05):
    """Vértices desplazados desde el centroide: puntos de paso del grafo de visibilidad."""
    cx = sum(p[0] for p in poly)/len(poly); cy = sum(p[1] for p in poly)/len(poly)
    out = []
    for x, y in poly:
        d = math.hypot(x-cx, y-cy)
        out.append((x+(x-cx)*margin/d, y+(y-cy)*margin/d))
    return out

def visibility_paths(points, polys):
    """Camino más corto libre de obstáculos entre cada par de puntos (Dijkstra)."""
    nodes = list(points) + [v for poly in polys for v in inflate(poly)]
    n = len(nodes)
    adj = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i+1, n):
            if not blocked(nodes[i], nodes[j], polys):
                d = math.dist(nodes[i], nodes[j])
                adj[i].append((j, d)); adj[j].append((i, d))
    paths = {}
    for s in range(len(points)):
        dist, prev, heap = {s: 0.0}, {}, [(0.0, s)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, w in adj[u]:
                if d+w < dist.get(v, math.inf):
                    dist[v], prev[v] = d+w, u
                    heapq.heappush(heap, (d+w, v))
        for t in range(len(points)):
            if t == s:
                continue
            if t not in dist:
                raise ValueError(f"punto {t} inalcanzable desde {s}")
            path, u = [t], t
            while u != s:
                u = prev[u]; path.append(u)
            paths[s, t] = [nodes[k] for k in reversed(path)]
    return paths
