#!/usr/bin/env python3
"""Genetic algorithm optimizer."""
import sys, random, math
random.seed(42)
target=sys.argv[1] if len(sys.argv)>1 else "Hello, World!"
pop_size=200; mut_rate=0.02
def fitness(s): return sum(a==b for a,b in zip(s,target))
def mutate(s):
    s=list(s)
    for i in range(len(s)):
        if random.random()<mut_rate: s[i]=chr(random.randint(32,126))
    return ''.join(s)
def crossover(a,b):
    p=random.randint(0,len(a)-1)
    return a[:p]+b[p:]
pop=[''.join(chr(random.randint(32,126)) for _ in target) for _ in range(pop_size)]
for gen in range(1000):
    pop.sort(key=fitness,reverse=True)
    if fitness(pop[0])==len(target): print(f"Gen {gen}: '{pop[0]}' ✓"); break
    if gen%20==0: print(f"Gen {gen}: '{pop[0]}' ({fitness(pop[0])}/{len(target)})")
    parents=pop[:pop_size//4]
    pop=parents[:]
    while len(pop)<pop_size:
        a,b=random.choice(parents),random.choice(parents)
        pop.append(mutate(crossover(a,b)))
