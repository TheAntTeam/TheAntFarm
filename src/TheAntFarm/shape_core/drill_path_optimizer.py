# from: https://github.com/ezstoltz/genetic-algorithm
import logging
import operator
import random
from collections import deque
from typing import Iterable, List, Optional, Tuple, Union

import numpy as np
from scipy.spatial import distance

logger = logging.getLogger(__name__)


class DrillPathOptimizer:
    """
    Optimizes the path for visiting a set of 2D coordinates (Traveling Salesperson Problem).
    Provides multiple algorithms with different trade-offs between speed and optimality.
    """

    OPTIMIZATION_TYPES = ("nearest_insertion", "two_opt", "hybrid_ils")

    # Smallest gain of a move, to not follow the rounding errors
    MIN_IMPROVEMENT = 1e-9
    # Largest number of consecutive points involved in a perturbation
    PERTURBATION_WINDOW = 50
    # Perturbations of hybrid_ils: more points need more of them to be all involved
    ILS_MIN_ITERATIONS = 500
    ILS_ITERATIONS_PER_POINT = 5

    def __init__(self, coords: List[Tuple[float, float]], optimizer_type: str = "nearest_insertion") -> None:
        """
        Initialize the Optimizer.

        :param coords: List of (x, y) coordinates to visit.
        :param optimizer_type: The algorithm to use ('nearest_insertion', 'two_opt', 'genetic', 'hybrid_ils').
        """
        self.coords = np.array(coords)
        self.v = len(coords)
        # Pre-calculate distance matrix for efficiency
        self.distances = distance.cdist(self.coords, self.coords, "euclidean")
        self.optimizer_type = optimizer_type

    def set_optimization_type(self, opt_type: str) -> bool:
        """Sets the optimization algorithm."""
        if opt_type in self.OPTIMIZATION_TYPES:
            # TODO: change the list of optimization types, removing genetic and adding hybrid_ils.
            #       Once done, remove the code of the genetic algorithm.
            if opt_type == "genetic":
                self.optimizer_type = "hybrid_ils"
            else:
                self.optimizer_type = opt_type
            return True
        else:
            return False

    def get_optimization_type(self) -> str:
        """Returns the current optimization algorithm."""
        return self.optimizer_type

    def get_optimization_types(self) -> Tuple[str, ...]:
        """Returns the available optimization algorithms."""
        return self.OPTIMIZATION_TYPES

    def calculate_path_distance(self, path: List[int]) -> float:
        """Calculates the total Euclidean distance of a path (list of indices)."""
        # Use numpy advanced indexing to sum distances between consecutive points
        # path[:-1] are the start points, path[1:] are the end points of segments
        total_distance = np.sum(self.distances[path[:-1], path[1:]])
        return float(total_distance)

    def nearest_insertion(self, points: Union[List[Tuple[float, float]], np.ndarray]) -> List[int]:
        """
        Solves TSP using the Nearest Insertion heuristic.
        Starts from the point closest to (0,0), which stays the first one, and iteratively inserts the
        unvisited point nearest to the path at the position that minimizes the detour.
        """
        num_points = len(points)
        first = int(np.argmin(distance.cdist([(0.0, 0.0)], points, "euclidean")))

        path = np.empty(num_points, dtype=int)
        path[0] = first
        # Distance of every point from the path; infinite for the points already in the path
        to_path = self.distances[first].copy()
        to_path[first] = np.inf

        for size in range(1, num_points):
            point = int(np.argmin(to_path))
            from_point = self.distances[point, path[:size]]
            # Detour of the insertion after each point of the path: after the last one it is a new end
            detours = from_point.copy()
            detours[:-1] += from_point[1:] - self.distances[path[: size - 1], path[1:size]]
            position = int(np.argmin(detours)) + 1

            path[position + 1 : size + 1] = path[position:size].copy()
            path[position] = point
            np.minimum(to_path, self.distances[point], out=to_path)
            to_path[path[: size + 1]] = np.inf

        return path.tolist()

    def two_opt(self, path: List[int]) -> List[int]:
        """
        Refines a path using the 2-opt local search algorithm.
        Swaps two edges, or moves the end of the path, as long as the total distance decreases.
        The first point is fixed; ``path`` is not modified.
        """
        best_path = np.array(path, dtype=int)
        improved = True
        while improved:
            # The changes of a pass can make other moves possible: stop after a pass without changes
            improved = self._improve_around(best_path, best_path.tolist())
        return best_path.tolist()

    def _improve_around(self, path: np.ndarray, points: Iterable[int]) -> bool:
        """
        Applies the 2-opt moves that involve the edges of ``points``, then the ones of the points moved.
        ``path`` is modified in place. Returns True when it has been improved.
        """
        improved = False
        queue = deque(dict.fromkeys(points))
        queued = set(queue)
        while queue:
            point = queue.popleft()
            queued.discard(point)
            position = int(np.flatnonzero(path == point)[0])
            for i in (position, position + 1):
                if not 0 < i < len(path):
                    continue
                changed = self._apply_best_swap(path, i)
                if changed:
                    improved = True
                    changed = [p for p in changed if p not in queued]
                    queue.extend(changed)
                    queued.update(changed)
                    break
        return improved

    def _apply_best_swap(self, path: np.ndarray, i: int) -> List[int]:
        """
        Applies the best 2-opt move that removes the edge (path[i-1], path[i]).
        Returns the ends of the edges that changed, an empty list when no move is an improvement.
        """
        a, b = path[i - 1], path[i]
        starts, ends = path[:-1], path[1:]
        d_ab = self.distances[a, b]
        # The edge (p, q) is replaced together with (a, b) by (a, p) and (b, q)
        deltas = self.distances[a, starts] + self.distances[b, ends] - d_ab - self._edge_lengths(path)
        deltas[i - 1] = 0.0
        k = int(np.argmin(deltas)) + 1
        delta = deltas[k - 1]

        # Reversing the end of the path replaces (a, b) only
        tail_delta = self.distances[a, path[-1]] - d_ab
        if min(delta, tail_delta) >= -self.MIN_IMPROVEMENT:
            return []
        if tail_delta < delta:
            changed = [int(a), int(b), int(path[-1])]
            path[i:] = path[i:][::-1].copy()
        else:
            changed = [int(a), int(b), int(path[k - 1]), int(path[k])]
            start, end = min(i, k), max(i, k)
            path[start:end] = path[start:end][::-1].copy()
        return changed

    def _edge_lengths(self, path: np.ndarray) -> np.ndarray:
        return self.distances[path[:-1], path[1:]]

    def _perturbation(self, path: np.ndarray, rng: random.Random) -> List[int]:
        """
        Applies a 'Double Bridge' move to perturb the solution: two consecutive segments are exchanged, which
        2-opt cannot undo with a single move. The segments are short, so only a part of the path has to be
        optimized again. ``path`` is modified in place; the first point does not move.

        Returns the ends of the edges that changed.
        """
        n = len(path)
        window = min(n - 1, self.PERTURBATION_WINDOW)
        offset = rng.randint(1, n - window)
        # Segments: B=[i:j] and C=[j:k], both with at least one point
        i, j, k = sorted(offset + cut for cut in rng.sample(range(window + 1), 3))
        path[i:k] = np.concatenate((path[j:k], path[i:j]))

        middle = i + k - j
        ends = {i - 1, i, middle - 1, middle, k - 1, min(k, n - 1)}
        return path[sorted(ends)].tolist()

    def hybrid_ils(self, path: List[int], max_iterations: int = 50) -> List[int]:
        """
        Iterated Local Search (ILS) algorithm.
        Combines Local Search (2-opt) with Perturbation (Double Bridge) to find high-quality solutions.
        The same points always give the same path; ``path`` is not modified.

        :param path: Initial path.
        :param max_iterations: Number of perturbation-optimization cycles.
        """
        best_path = np.array(self.two_opt(path), dtype=int)
        if len(best_path) < 3:
            return best_path.tolist()
        best_distance = float(self._edge_lengths(best_path).sum())
        logger.info(f"ILS Start Distance: {best_distance:.4f}")

        rng = random.Random(0)
        for i in range(max_iterations):
            candidate = best_path.copy()
            changed = self._perturbation(candidate, rng)
            # Only the edges around the perturbation can be improved: the rest is already optimized
            self._improve_around(candidate, changed)

            candidate_distance = float(self._edge_lengths(candidate).sum())
            if candidate_distance < best_distance - self.MIN_IMPROVEMENT:
                best_distance = candidate_distance
                best_path = candidate
                logger.debug(f"ILS Improvement at iter {i}: {best_distance:.4f}")

        return self.two_opt(best_path.tolist())

    def get_optimized_path(self) -> List[Tuple[float, float]]:
        """
        Executes the selected optimization algorithm and returns the optimized coordinates.
        """
        path_ids = list(range(len(self.coords)))
        start_distance = self.calculate_path_distance(path_ids)

        logger.info(f"Selected OPT type: {self.optimizer_type}")
        logger.info(f"Initial Distance: {start_distance:.4f}")

        if self.optimizer_type == "two_opt":
            # 2-opt is a local search, so it needs an initial path.
            # Start with a good heuristic
            path_ids = self.nearest_insertion(self.coords)
            path_ids = self.two_opt(path_ids)

        elif self.optimizer_type == "nearest_insertion":
            path_ids = self.nearest_insertion(self.coords)

        elif self.optimizer_type == "hybrid_ils":
            # Start with a good construction heuristic
            path_ids = self.nearest_insertion(self.coords)
            # Refine with Iterated Local Search
            iterations = max(self.ILS_MIN_ITERATIONS, self.ILS_ITERATIONS_PER_POINT * self.v)
            path_ids = self.hybrid_ils(path_ids, max_iterations=iterations)

        # elif self.optimizer_type == "genetic":
        #     # Genetic algorithm benefits from a decent initial solution
        #     path_ids = self.nearest_insertion(self.coords)
        #     # Pass pre-calculated distances to avoid re-computation
        #     go = GeneticOptimizer(self.coords, self.distances)
        #     path_ids = go.get_optimized_path(city_list=path_ids)

        final_distance = self.calculate_path_distance(path_ids)
        logger.info(f"Final Distance: {final_distance:.4f}")

        return self.coords[path_ids].tolist()


class _Cities:
    """Helper class for GeneticOptimizer to manage city coordinates and distances."""

    def __init__(self, coords: np.ndarray, distances: Optional[np.ndarray] = None) -> None:
        self.coords = coords
        if distances is not None:
            self.distances = distances
        else:
            self.distances = distance.cdist(coords, coords, "euclidean")

    def length(self, path0: np.ndarray, path1: np.ndarray) -> float:
        return float(np.sum(self.distances[path0, path1]))


class _Fitness:
    """Helper class for GeneticOptimizer to calculate fitness of a route."""

    def __init__(self, route: np.ndarray, cities: _Cities) -> None:
        self.route = route
        self.cities = cities
        self.distance = 0.0
        self.fitness = 0.0

    def route_distance(self) -> float:
        if self.distance == 0:
            route0 = self.route
            route1 = np.roll(self.route, -1)
            self.distance = self.cities.length(route0, route1)
        return self.distance

    def route_fitness(self) -> float:
        if self.fitness == 0:
            dist = self.route_distance()
            if dist == 0:
                self.fitness = float("inf")
            else:
                self.fitness = 1 / dist
        return self.fitness


class GeneticOptimizer:
    """
    Solves TSP using a Genetic Algorithm.
    """

    def __init__(self, points_coord: np.ndarray, distances: Optional[np.ndarray] = None) -> None:
        self.points_coord = points_coord
        self.population: List[np.ndarray] = []
        # Pass pre-calculated distances to _Cities
        self.cities = _Cities(points_coord, distances)

    @staticmethod
    def create_route(city_list: np.ndarray) -> np.ndarray:
        route = city_list.copy()
        random.shuffle(route)
        return route

    def initial_population(self, pop_size: int, city_list: np.ndarray) -> List[np.ndarray]:
        population = [city_list]
        for _ in range(0, pop_size - 1):
            population.append(self.create_route(city_list))
        return population

    def rank_routes(self, population: List[np.ndarray]) -> List[Tuple[int, float]]:
        fitness_results = {}
        for i in range(0, len(population)):
            fitness_results[i] = _Fitness(population[i], self.cities).route_fitness()
        return sorted(fitness_results.items(), key=operator.itemgetter(1), reverse=True)

    def selection(self, pop_ranked: List[Tuple[int, float]], elite_size: int) -> List[int]:
        selection_results = []
        df = np.array(np.array(pop_ranked))
        cumsum = df[:, 1].cumsum()
        cum_perc = 100 * cumsum / df[:, 1].sum()

        for i in range(0, elite_size):
            selection_results.append(int(pop_ranked[i][0]))

        for _ in range(0, len(pop_ranked) - elite_size):
            pick = 100 * random.random()
            for i in range(0, len(pop_ranked)):
                if pick <= cum_perc[i]:
                    selection_results.append(int(pop_ranked[i][0]))
                    break
        return selection_results

    def mating_pool(self, population: List[np.ndarray], selection_results: List[int]) -> List[np.ndarray]:
        return [population[i] for i in selection_results]

    def breed(self, parent1: np.ndarray, parent2: np.ndarray) -> np.ndarray:
        child_p1 = []

        gene_a = int(random.random() * len(parent1))
        gene_b = int(random.random() * len(parent1))

        start_gene = min(gene_a, gene_b)
        end_gene = max(gene_a, gene_b)

        for i in range(start_gene, end_gene):
            child_p1.append(parent1[i])

        child_p2 = [item for item in parent2 if item not in child_p1]

        return np.array(child_p1 + child_p2)

    def breed_population(self, matingpool: List[np.ndarray], elite_size: int) -> List[np.ndarray]:
        children = []
        length = len(matingpool) - elite_size
        pool = matingpool.copy()
        random.shuffle(pool)

        # Keep elite
        children.extend(matingpool[:elite_size])

        for i in range(0, length):
            child = self.breed(pool[i], pool[len(matingpool) - i - 1])
            children.append(child)
        return children

    def mutate(self, individual: np.ndarray, mutation_rate: float) -> np.ndarray:
        for swapped in range(len(individual)):
            if random.random() < mutation_rate:
                swap_with = int(random.random() * len(individual))

                city1 = individual[swapped]
                city2 = individual[swap_with]

                individual[swapped] = city2
                individual[swap_with] = city1
        return individual

    def mutate_population(self, population: List[np.ndarray], mutation_rate: float) -> List[np.ndarray]:
        mutated_pop = []
        for ind in range(0, len(population)):
            mutated_ind = self.mutate(population[ind], mutation_rate)
            mutated_pop.append(mutated_ind)
        return mutated_pop

    def next_generation(self, current_gen: List[np.ndarray], elite_size: int, mutation_rate: float) -> List[np.ndarray]:
        pop_ranked = self.rank_routes(current_gen)
        selection_results = self.selection(pop_ranked, elite_size)
        matingpool = self.mating_pool(current_gen, selection_results)
        children = self.breed_population(matingpool, elite_size)
        next_generation = self.mutate_population(children, mutation_rate)
        return next_generation

    def genetic_algorithm(
        self, population: np.ndarray, pop_size: int, elite_size: int, mutation_rate: float, generations: int
    ) -> np.ndarray:
        pop = self.initial_population(pop_size, population)

        # Progress logging
        log_interval = max(1, int(generations / 10))

        for i in range(0, generations):
            pop = self.next_generation(pop, elite_size, mutation_rate)
            if (i + 1) % log_interval == 0:
                progress = (i + 1) / generations * 100
                logger.debug(f"Genetic Algorithm Progress: {progress:.1f}%")

        best_route_index = self.rank_routes(pop)[0][0]
        best_route = pop[best_route_index]
        return best_route

    def get_optimized_path(self, city_list: Optional[List[int]] = None) -> List[int]:
        points_coord = np.array(self.points_coord)
        if city_list is None:
            city_list_arr = np.array(range(0, len(points_coord)))
        else:
            city_list_arr = np.array(city_list)

        best_route = self.genetic_algorithm(
            population=city_list_arr, pop_size=400, elite_size=50, mutation_rate=0.02, generations=800
        )

        # Removed the rotation logic (np.roll) as it is incorrect for open paths.
        # The path should respect the order found by the genetic algorithm.

        return best_route.tolist()
