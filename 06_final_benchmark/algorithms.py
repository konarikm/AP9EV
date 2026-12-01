"""Evolutionary algorithms from assignments #2-#5, prepared for the final GNBG benchmark.

The algorithms are ported from the notebooks of the previous assignments. The only change is that
they no longer build their own per-evaluation history: the Problem wrapper counts evaluations,
records the best-so-far error and stops the run when the budget is exhausted or the error drops
below the acceptance threshold.
"""

import numpy as np

from gnbg import load_gnbg

CHECKPOINT_STEP = 500  # best-so-far error is recorded every CHECKPOINT_STEP evaluations


class StopOptimization(Exception):
    """Raised by Problem when the run has to end (budget exhausted or optimum reached)."""


class Problem:
    """Fitness function wrapper: counts evaluations, tracks the best error and the convergence curve."""

    def __init__(self, func, optimum_value, max_evals, threshold=1e-8, checkpoint_step=CHECKPOINT_STEP):
        self.func = func
        self.optimum_value = optimum_value
        self.max_evals = max_evals
        self.threshold = threshold
        self.checkpoint_step = checkpoint_step
        self.evals = 0
        self.best_error = np.inf
        self.reach_point = None  # evaluation at which the error dropped below the threshold
        self.curve = np.full(max_evals // checkpoint_step, np.nan)

    def __call__(self, x):
        if self.evals >= self.max_evals:
            raise StopOptimization
        value = self.func(x)
        error = max(value - self.optimum_value, 0.0)
        self.evals += 1
        if error < self.best_error:
            self.best_error = error
        if self.evals % self.checkpoint_step == 0:
            self.curve[self.evals // self.checkpoint_step - 1] = self.best_error
        if self.best_error < self.threshold:
            self.reach_point = self.evals
            raise StopOptimization
        return value

    def finished_curve(self):
        # After an early stop the remaining checkpoints keep the final best error
        curve = self.curve.copy()
        curve[np.isnan(curve)] = self.best_error
        return curve


# ---------------------------------------------------------------------------
# Real-valued GA (assignment #2)
# ---------------------------------------------------------------------------

def run_real_valued_ga(
    fitness_func, bounds, dimension, max_evals,
    pop_size=50, mutation_type="gaussian", sigma=None, mutation_rate=None,
):
    min_b, max_b = bounds

    # Default mutation probability: 1 / D
    if mutation_rate is None:
        mutation_rate = 1.0 / dimension

    # Default sigma for Gaussian mutation: 10% of the domain range
    if sigma is None:
        sigma = (max_b - min_b) * 0.1

    # Initialize population randomly
    population = np.random.uniform(min_b, max_b, size=(pop_size, dimension))
    fitness_scores = np.array([fitness_func(ind) for ind in population])

    evals_count = pop_size
    best_fitness = np.min(fitness_scores)

    while evals_count < max_evals:
        def select():
            # Tournament selection (minimize)
            idx = np.random.choice(pop_size, 3, replace=False)
            return population[idx[np.argmin(fitness_scores[idx])]]

        new_pop = []
        new_fits = []

        # Elitism: preserve top 1
        elite_idx = np.argmin(fitness_scores)
        new_pop.append(population[elite_idx].copy())
        new_fits.append(fitness_scores[elite_idx])

        while len(new_pop) < pop_size and evals_count < max_evals:
            p1, p2 = select(), select()

            # Single-point crossover between dimensions
            cut = np.random.randint(1, dimension)
            c1 = np.concatenate((p1[:cut], p2[cut:]))
            c2 = np.concatenate((p2[:cut], p1[cut:]))

            def mutate_real(chrom):
                mutated = chrom.copy()
                mask = np.random.rand(dimension) < mutation_rate
                for i in range(dimension):
                    if mask[i]:
                        if mutation_type == "gaussian":
                            # Add N(0, sigma^2) noise
                            mutated[i] += np.random.normal(0, sigma)
                        else:
                            # Absolute random uniform replacement
                            mutated[i] = np.random.uniform(min_b, max_b)
                # Keep within bounds
                return np.clip(mutated, min_b, max_b)

            c1 = mutate_real(c1)
            c2 = mutate_real(c2)

            f1 = fitness_func(c1)
            new_pop.append(c1)
            new_fits.append(f1)
            evals_count += 1
            best_fitness = min(best_fitness, f1)

            if len(new_pop) < pop_size and evals_count < max_evals:
                f2 = fitness_func(c2)
                new_pop.append(c2)
                new_fits.append(f2)
                evals_count += 1
                best_fitness = min(best_fitness, f2)

        population = np.array(new_pop[:pop_size])
        fitness_scores = np.array(new_fits[:pop_size])

    return best_fitness


# ---------------------------------------------------------------------------
# Differential evolution: Rand/1, Best/1, jDE (assignment #3)
# ---------------------------------------------------------------------------

def run_de(
    fitness_func, bounds, dimension, max_evals,
    strategy="rand", adaptive=False, pop_size=50,
    F=0.5, CR=0.8, tau1=0.1, tau2=0.1,
):
    # strategy: "rand" (Rand/1) or "best" (Best/1)
    # adaptive: True enables jDE self-adaptation of F and CR
    min_b, max_b = bounds

    # Initialize population randomly within bounds
    population = np.random.uniform(min_b, max_b, size=(pop_size, dimension))
    fitness_scores = np.array([fitness_func(ind) for ind in population])
    evals_count = pop_size

    # Per-individual control parameters (only changed when adaptive)
    F_values = np.full(pop_size, F)
    CR_values = np.full(pop_size, CR)

    best_so_far = np.min(fitness_scores)

    while evals_count < max_evals:
        best_idx = np.argmin(fitness_scores)

        for i in range(pop_size):
            if evals_count >= max_evals:
                break

            # jDE: randomly regenerate F and CR of this individual
            F_i, CR_i = F_values[i], CR_values[i]
            if adaptive:
                if np.random.rand() < tau1:
                    F_i = 0.1 + 0.8 * np.random.rand()
                if np.random.rand() < tau2:
                    CR_i = np.random.rand()

            # Mutation: pick distinct indices different from i
            candidates = [j for j in range(pop_size) if j != i]
            if strategy == "best":
                r1, r2 = np.random.choice(candidates, size=2, replace=False)
                mutant = population[best_idx] + F_i * (population[r1] - population[r2])
            else:
                r1, r2, r3 = np.random.choice(candidates, size=3, replace=False)
                mutant = population[r1] + F_i * (population[r2] - population[r3])
            mutant = np.clip(mutant, min_b, max_b)

            # Binomial crossover (at least one gene is taken from the mutant)
            cross_mask = np.random.rand(dimension) < CR_i
            cross_mask[np.random.randint(dimension)] = True
            trial = np.where(cross_mask, mutant, population[i])

            # Greedy selection
            trial_fitness = fitness_func(trial)
            evals_count += 1
            if trial_fitness <= fitness_scores[i]:
                population[i] = trial
                fitness_scores[i] = trial_fitness
                F_values[i], CR_values[i] = F_i, CR_i

            best_so_far = min(best_so_far, fitness_scores[i])

    return best_so_far


# ---------------------------------------------------------------------------
# Particle swarm optimization (assignment #4)
# ---------------------------------------------------------------------------

def run_pso(
    fitness_func, bounds, dimension, max_evals,
    w_start=0.7, w_end=0.7, c1=1.49618, c2=1.49618,
    topology="global", neighborhood=3, pop_size=50,
):
    # topology: "global" (star) or "ring" (neighborhood particles on each side by index)
    # w_start == w_end gives constant inertia, otherwise it decreases linearly
    min_b, max_b = bounds
    v_max = 0.2 * (max_b - min_b)

    # Initialize positions randomly within bounds, velocities start at zero
    positions = np.random.uniform(min_b, max_b, size=(pop_size, dimension))
    velocities = np.zeros((pop_size, dimension))
    fitness_scores = np.array([fitness_func(p) for p in positions])
    evals_count = pop_size

    # Personal best positions and their fitness
    pbest_pos = positions.copy()
    pbest_fit = fitness_scores.copy()
    best_so_far = np.min(fitness_scores)

    # Ring neighborhood: indices i-N, ..., i, ..., i+N (cyclic)
    offsets = np.arange(-neighborhood, neighborhood + 1)
    neighbors = (np.arange(pop_size)[:, None] + offsets) % pop_size

    while evals_count < max_evals:
        # Inertia weight decreasing linearly with the consumed evaluation budget
        w = w_start - (w_start - w_end) * evals_count / max_evals

        # Social guide (gBest) for each particle according to the topology
        if topology == "ring":
            best_neighbor = neighbors[np.arange(pop_size), np.argmin(pbest_fit[neighbors], axis=1)]
            guides = pbest_pos[best_neighbor]
        else:
            guides = np.tile(pbest_pos[np.argmin(pbest_fit)], (pop_size, 1))

        # Velocity update with per-component random numbers, clamped to v_max
        r1 = np.random.rand(pop_size, dimension)
        r2 = np.random.rand(pop_size, dimension)
        velocities = (w * velocities
                      + c1 * r1 * (pbest_pos - positions)
                      + c2 * r2 * (guides - positions))
        velocities = np.clip(velocities, -v_max, v_max)

        # Position update (particles may leave the search space)
        positions = positions + velocities

        for i in range(pop_size):
            if evals_count >= max_evals:
                break

            # Particles outside the search space are not evaluated
            if np.any(positions[i] < min_b) or np.any(positions[i] > max_b):
                continue

            fitness = fitness_func(positions[i])
            evals_count += 1
            if fitness <= pbest_fit[i]:
                pbest_pos[i] = positions[i]
                pbest_fit[i] = fitness

            best_so_far = min(best_so_far, fitness)

    return best_so_far


# ---------------------------------------------------------------------------
# SOMA: All-To-Random, All-To-Best, All-To-All (assignment #5)
# ---------------------------------------------------------------------------

def run_soma(
    fitness_func, bounds, dimension, max_evals,
    strategy="best", pop_size=25, path_length=3.0, step=0.11, prt=0.3,
):
    # strategy: "random" (All-To-Random), "best" (All-To-Best) or "all" (All-To-All)
    min_b, max_b = bounds

    # Initialize the population randomly within bounds
    population = np.random.uniform(min_b, max_b, size=(pop_size, dimension))
    fitness_scores = np.array([fitness_func(p) for p in population])
    evals_count = pop_size
    best_so_far = np.min(fitness_scores)

    # Steps along the path: t = step, 2*step, ..., <= path_length (t = 0 is the start itself)
    t_values = step * np.arange(1, int(np.floor(path_length / step + 1e-9)) + 1)

    def migrate(start, leader):
        # Jump from start towards (and past) the leader, return the best position on the path
        nonlocal evals_count, best_so_far

        # Perturbation vector, generated once for the whole path, at least one dimension moves
        prt_vector = np.random.rand(dimension) < prt
        if not prt_vector.any():
            prt_vector[np.random.randint(dimension)] = True

        best_pos, best_fit = None, np.inf
        for t in t_values:
            if evals_count >= max_evals:
                break

            candidate = start + (leader - start) * t * prt_vector

            # Out-of-bounds components are replaced by random values within bounds
            out = (candidate < min_b) | (candidate > max_b)
            candidate[out] = np.random.uniform(min_b, max_b, size=np.count_nonzero(out))

            fitness = fitness_func(candidate)
            evals_count += 1
            best_so_far = min(best_so_far, fitness)

            if fitness < best_fit:
                best_pos, best_fit = candidate, fitness

        return best_pos, best_fit

    while evals_count < max_evals:
        if strategy == "all":
            # Every individual migrates to all others, always starting from its original position;
            # positions are updated only after the whole population has finished migrating
            new_population = population.copy()
            new_fitness = fitness_scores.copy()
            for i in range(pop_size):
                for leader_idx in range(pop_size):
                    if leader_idx == i or evals_count >= max_evals:
                        continue
                    pos, fit = migrate(population[i], population[leader_idx])
                    if fit <= new_fitness[i]:
                        new_population[i], new_fitness[i] = pos, fit
            population, fitness_scores = new_population, new_fitness
        else:
            # One leader per migration: the best individual or a randomly chosen one
            if strategy == "best":
                leader_idx = np.argmin(fitness_scores)
            else:
                leader_idx = np.random.randint(pop_size)
            leader = population[leader_idx].copy()

            for i in range(pop_size):
                if i == leader_idx or evals_count >= max_evals:
                    continue
                pos, fit = migrate(population[i], leader)
                # The individual moves to the best point of its path only if it is not worse
                if fit <= fitness_scores[i]:
                    population[i], fitness_scores[i] = pos, fit

    return best_so_far


# ---------------------------------------------------------------------------
# Benchmark configuration
# ---------------------------------------------------------------------------

SOMA_PARAMS = dict(path_length=3.0, step=0.11, prt=0.3)

# key (used in result file names) -> (display name, algorithm, parameters)
ALGORITHMS = {
    "ga": ("GA (Gaussova mutace)", run_real_valued_ga, dict(mutation_type="gaussian", pop_size=50)),
    "de_rand1": ("DE Rand/1", run_de, dict(strategy="rand", adaptive=False, F=0.5, CR=0.8, pop_size=50)),
    "de_best1": ("DE Best/1", run_de, dict(strategy="best", adaptive=False, F=0.5, CR=0.8, pop_size=50)),
    "jde": ("jDE", run_de, dict(strategy="rand", adaptive=True, F=0.5, CR=0.9, tau1=0.1, tau2=0.1, pop_size=50)),
    "pso_linear": ("PSO lineární w (globální)", run_pso,
                   dict(w_start=0.8, w_end=0.3, c1=2.0, c2=2.0, topology="global", pop_size=50)),
    "pso_const": ("PSO konstantní w (globální)", run_pso,
                  dict(w_start=0.7, w_end=0.7, c1=1.49618, c2=1.49618, topology="global", pop_size=50)),
    "pso_ring": ("PSO konstantní w (kruhová)", run_pso,
                 dict(w_start=0.7, w_end=0.7, c1=1.49618, c2=1.49618, topology="ring", neighborhood=3,
                      pop_size=50)),
    "soma_atr": ("SOMA All-To-Random", run_soma, dict(strategy="random", pop_size=25, **SOMA_PARAMS)),
    "soma_atb": ("SOMA All-To-Best", run_soma, dict(strategy="best", pop_size=25, **SOMA_PARAMS)),
    "soma_ata": ("SOMA All-To-All", run_soma, dict(strategy="all", pop_size=10, **SOMA_PARAMS)),
}

FUNCTIONS = [1, 5, 13]
NUM_RUNS = 31
THRESHOLD = 1e-8
BASE_SEED = 42


def run_single(func_idx, alg_key, run_idx, max_evals=None):
    """One independent run; returns (final error, convergence curve, FES at which threshold was hit)."""
    gnbg = load_gnbg(func_idx)
    if max_evals is None:
        max_evals = gnbg.max_evals  # 500 000 for f1-f15, 1 000 000 for f16-f24

    _, algorithm, params = ALGORITHMS[alg_key]
    problem = Problem(gnbg, gnbg.optimum_value, max_evals, threshold=THRESHOLD)

    # Same seed per run index, so all algorithms share the same sequence of random streams
    np.random.seed(BASE_SEED + run_idx)
    try:
        algorithm(problem, gnbg.bounds, gnbg.dimension, max_evals, **params)
    except StopOptimization:
        pass

    reach = problem.reach_point if problem.reach_point is not None else -1
    return problem.best_error, problem.finished_curve(), reach
