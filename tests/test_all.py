"""Juegos de prueba: geometría, validez de rutas y B&B frente a fuerza bruta."""
import itertools, unittest
from common.generate import make
from common.geometry import segments_intersect, blocked
from common.pareto import Archive, hypervolume
from common.problem import Problem
from exact_bb import solver as bb
from geo_heuristic import solver as geo

class Tests(unittest.TestCase):
    def test_geometry(self):
        self.assertTrue(segments_intersect((0, 0), (2, 2), (0, 2), (2, 0)))
        self.assertFalse(segments_intersect((0, 0), (1, 0), (0, 1), (1, 1)))
        self.assertTrue(blocked((0, 1), (3, 1), [[(1, 0), (2, 0), (2, 2), (1, 2)]]))

    def test_hypervolume(self):
        self.assertAlmostEqual(hypervolume([(0, 0, 0)], (1, 1, 1)), 1)

    def test_bb_matches_brute_force(self):
        for seed in (1, 2, 3):
            p = Problem(make(6, seed))
            brute = Archive()
            for perm in itertools.permutations(range(1, 7)):
                brute.add_tour(p, list(perm), p.evaluate(perm, cap=None))
            exact, info = bb.solve(p)
            self.assertTrue(info["complete"])
            a, b = exact.front(), brute.front()
            self.assertEqual(len(a), len(b))
            for x, y in zip(a, b):
                for u, v in zip(x, y):
                    self.assertAlmostEqual(u, v, places=6)

    def test_routes_valid(self):
        p = Problem(make(10, 5))
        for obj, route in geo.solve(p)[0].items:
            self.assertEqual(sorted(x for x in route if 1 <= x <= p.n), list(range(1, p.n+1)))
            battery, dist = p.capacity, 0
            for a, b in zip(route, route[1:]):
                battery -= p.w[a, b][2]; dist += p.w[a, b][0]
                self.assertGreaterEqual(battery, -1e-9)
                for u, v in zip(p.paths[a, b], p.paths[a, b][1:]):
                    self.assertFalse(blocked(u, v, p.data["no_fly"]))
                if b in p.stations: battery = p.capacity
            self.assertAlmostEqual(dist, obj[0])

if __name__ == "__main__":
    unittest.main()
