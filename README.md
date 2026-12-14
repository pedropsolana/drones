# Planificación multiobjetivo de rutas de drones en entornos urbanos

Circuito hamiltoniano desde el hub que visita todos los destinos una vez, evita zonas no-fly
y minimiza a la vez distancia, riesgo acumulado y número de recargas (frente de Pareto).

## Estructura
- `common/` — geometría (orientación, intersección de segmentos, grafo de visibilidad), modelo del problema, archivo de Pareto y métricas, generador de instancias.
- `exact_bb/` — Branch-and-Bound multiobjetivo con cotas inferiores y dominancia.
- `geo_heuristic/` — heurística geométrica: visibilidad + vecino más cercano / barrido angular + 2-opt con pesos.
- `metaheuristic/` — simulated annealing multiobjetivo con archivo de Pareto.
- `instances/` — dataset: `n10.json`, `n15.json`, `n20.json`, `n25.json`.
- `results/` — datos brutos, `results.json` y gráficas.
- `tests/` — pruebas (geometría, hipervolumen, B&B frente a fuerza bruta, validez de rutas).

## Uso (Python ≥ 3.9, `pip install -r requirements.txt`)
```
make run INSTANCE=instances/n15.json ALG=bb   # ALG = bb | geo | sa
make test
make instances      # regenera el dataset (semillas fijas)
make experiments    # 5 réplicas por algoritmo e instancia + gráficas (~15 min)
```

## Formato de instancia (.json)
`hub` [x,y] en km; `destinations` y `stations` (estaciones de recarga) listas de [x,y];
`no_fly` lista de polígonos; `risk_zones` lista de [cx, cy, sigma, intensidad];
`wind` [wx, wy]; `battery` capacidad en unidades de energía.
