#!/usr/bin/env python3
"""genetic - Genetic algorithm framework (string evolution, TSP, function optimization)."""

import sys, random, math, string

class GA:
    def __init__(self, pop_size=100, mutation_rate=0.01, crossover_rate=0.7, elitism=2):
        self.pop_size = pop_size
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elitism = elitism

    def evolve(self, population, fitness_fn, generations, verbose=True):
        for gen in range(generations):
            scored = [(ind, fitness_fn(ind)) for ind in population]
            scored.sort(key=lambda x: x[1], reverse=True)
            best = scored[0]
            if verbose and (gen % max(1, generations // 10) == 0 or gen == generations - 1):
                print(f"  Gen {gen:5d}: fitness={best[1]:.4f} best={self._display(best[0])}")
            # selection + reproduction
            new_pop = [s[0] for s in scored[:self.elitism]]
            while len(new_pop) < self.pop_size:
                p1 = self._tournament(scored)
                p2 = self._tournament(scored)
                if random.random() < self.crossover_rate:
                    c1, c2 = self._crossover(p1, p2)
                else:
                    c1, c2 = list(p1), list(p2)
                self._mutate(c1)
                self._mutate(c2)
                new_pop.extend([c1, c2])
            population = new_pop[:self.pop_size]
        return scored[0]

    def _tournament(self, scored, k=3):
        selected = random.sample(scored, min(k, len(scored)))
        return list(max(selected, key=lambda x: x[1])[0])

    def _crossover(self, p1, p2):
        pt = random.randint(1, len(p1) - 1)
        return list(p1[:pt]) + list(p2[pt:]), list(p2[:pt]) + list(p1[pt:])

    def _mutate(self, ind):
        for i in range(len(ind)):
            if random.random() < self.mutation_rate:
                ind[i] = self._random_gene(ind[i])

    def _random_gene(self, current):
        if isinstance(current, str):
            return random.choice(string.printable[:95])
        return current + random.gauss(0, 0.5)

    def _display(self, ind):
        if all(isinstance(g, str) for g in ind):
            return ''.join(ind)[:50]
        return str(ind[:5]) + '...'

def cmd_string(args):
    """Evolve toward a target string."""
    target = args[0] if args else "Hello, World!"
    gens = int(args[1]) if len(args) > 1 else 500
    ga = GA(pop_size=200, mutation_rate=0.02)
    population = [[random.choice(string.printable[:95]) for _ in range(len(target))]
                   for _ in range(ga.pop_size)]
    def fitness(ind):
        return sum(1 for a, b in zip(ind, target) if a == b) / len(target)
    best, score = ga.evolve(population, fitness, gens)
    result = ''.join(best)
    print(f"\nTarget:  \"{target}\"")
    print(f"Result:  \"{result}\"")
    print(f"Fitness: {score:.4f}")

def cmd_optimize(args):
    """Optimize a math function (find minimum)."""
    expr = args[0] if args else 'x**2 + y**2'
    gens = int(args[1]) if len(args) > 1 else 200
    ga = GA(pop_size=100, mutation_rate=0.1, crossover_rate=0.8)
    population = [[random.uniform(-10, 10), random.uniform(-10, 10)]
                   for _ in range(ga.pop_size)]
    def fitness(ind):
        x, y = ind[0], ind[1]
        try: val = eval(expr, {'__builtins__': {}, 'x': x, 'y': y,
                                'sin': math.sin, 'cos': math.cos, 'sqrt': abs,
                                'pi': math.pi, 'e': math.e, 'abs': abs})
        except: val = float('inf')
        return -val  # minimize
    best, score = ga.evolve(population, fitness, gens)
    print(f"\nf(x,y) = {expr}")
    print(f"Minimum at x={best[0]:.6f}, y={best[1]:.6f}")
    print(f"f(x,y) = {-score:.6f}")

def cmd_tsp(args):
    """Solve Traveling Salesman Problem."""
    n = int(args[0]) if args else 10
    random.seed(42)
    cities = [(random.uniform(0, 100), random.uniform(0, 100)) for _ in range(n)]
    def distance(route):
        d = 0
        for i in range(len(route)):
            x1, y1 = cities[route[i]]
            x2, y2 = cities[route[(i+1) % len(route)]]
            d += math.sqrt((x1-x2)**2 + (y1-y2)**2)
        return d
    # OX crossover for permutations
    ga = GA(pop_size=200, mutation_rate=0.05, elitism=5)
    def ox_crossover(p1, p2):
        n = len(p1)
        a, b = sorted(random.sample(range(n), 2))
        c1 = [None] * n
        c1[a:b] = p1[a:b]
        fill = [g for g in p2 if g not in c1[a:b]]
        j = 0
        for i in range(n):
            if c1[i] is None:
                c1[i] = fill[j]; j += 1
        return c1
    ga._crossover = lambda p1, p2: (ox_crossover(p1, p2), ox_crossover(p2, p1))
    def swap_mutate(ind):
        for i in range(len(ind)):
            if random.random() < ga.mutation_rate:
                j = random.randint(0, len(ind)-1)
                ind[i], ind[j] = ind[j], ind[i]
    ga._mutate = swap_mutate
    ga._display = lambda ind: f"dist={distance(ind):.2f}"
    population = [random.sample(range(n), n) for _ in range(ga.pop_size)]
    fitness_fn = lambda ind: -distance(ind)
    best, score = ga.evolve(population, fitness_fn, 500)
    print(f"\n{n} cities, best distance: {distance(best):.2f}")
    print(f"Route: {' → '.join(str(c) for c in best)}")

CMDS = {
    'string': (cmd_string, '[TARGET] [GENS] — evolve toward target string'),
    'optimize': (cmd_optimize, '[EXPR] [GENS] — minimize f(x,y)'),
    'tsp': (cmd_tsp, '[N] — traveling salesman (default 10 cities)'),
}

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print("Usage: genetic <command> [args...]")
        for n, (_, d) in sorted(CMDS.items()):
            print(f"  {n:10s} {d}")
        sys.exit(0)
    cmd = sys.argv[1]
    if cmd not in CMDS: print(f"Unknown: {cmd}", file=sys.stderr); sys.exit(1)
    CMDS[cmd][0](sys.argv[2:])

if __name__ == '__main__':
    main()
