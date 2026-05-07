import copy
import json
import random


class RuleBasedGA:
    """
    Genetic algorithm for rule-based classification.
    """

    def __init__(
        self,
        pop_size=50,
        generations=100,
        mutation_rate=0.1,
        mutation_range=0.1,
        crossover_rate=0.8,
        num_elites=3,
    ):
        # Store optional arguments
        self.pop_size = pop_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.mutation_range = mutation_range
        self.crossover_rate = crossover_rate
        self.num_elites = num_elites

        # List of individual agents
        self.population = []

        # Current best set of thresholds
        self.best_feature_set = None

        # Range of values for each feature to bound potential thresholds
        self.domain = {}

        # Stores the unique labels and feature names
        self.labels = []
        self.features = []

    def fit(self, X, y):
        """
        Trains the genetic algorithm on the feature sets (X) and labels (y).
        """
        # Get a list of the unique labels (classes) and unique feature names
        self.labels = list(set(y))
        self.features = list(X[0].keys())

        # Calculate the min and max values for each feature across the entire dataset
        for feat in self.features:
            feat_vals = [x[feat] for x in X]
            self.domain[feat] = (min(feat_vals), max(feat_vals))

        # Initialize the population randomly
        self._initialize_population()

        for _ in range(self.generations):
            # Evaluate individual fitness scores and sort from best to worst
            fitness_scores = [
                (individual, self._fitness(individual, X, y))
                for individual in self.population
            ]
            fitness_scores.sort(key=lambda item: item[1], reverse=True)

            # Store the current best thresholds
            self.best_feature_set = copy.deepcopy(fitness_scores[0][0])

            # In the rare chance the current best model is perfect, stop training early
            if fitness_scores[0][1] == 1.0:
                break

            # Start generating the next generation by keeping the best few individuals (elites)
            new_population = [
                copy.deepcopy(fitness_scores[i][0]) for i in range(self.num_elites)
            ]

            # Generate the remaining individuals from parent crossovers and mutations
            while len(new_population) < self.pop_size:
                # Randomly select two parent individuals
                parent1 = self._tournament_selection(fitness_scores)
                parent2 = self._tournament_selection(fitness_scores)

                # Generate a single child as a crossover of its parents
                child = self._crossover(parent1, parent2)

                # Mutate this child's threshold values to continue to explore potential solutions
                child = self._mutate(child)

                # Add to the new generation
                new_population.append(child)

            self.population = new_population

        return self

    def predict(self, X: list | tuple | dict):
        """Generates predictions for an array of feature dictionaries."""

        # Ensure the model has been trained first
        if not self.best_feature_set:
            raise ValueError("The model is not trained yet, call fit() first.")

        # Predict the class for each input set of features if provided a list
        if type(X) is list or type(X) is tuple:
            return [self._predict_single(self.best_feature_set, x) for x in X]
        else:
            return self._predict_single(self.best_feature_set, X)

    def get_best_features(self):
        """Returns the dictionary of the best feature boundaries."""
        return self.best_feature_set

    def load_trained_model(self, model_path):
        """Loads a trained model."""
        with open(model_path, "r") as f:
            trained_model = json.load(f)

        self.best_feature_set = trained_model["best_features"]
        self.domain = trained_model["domain"]
        self.labels = list(set(trained_model["best_features"].keys()))
        self.features = list(next(iter(trained_model["best_features"].values())))

    def save_trained_model(self, model_path):
        """Saves the trained model."""
        with open(model_path, "w") as f:
            json.dump(
                {"best_features": self.best_feature_set, "domain": self.domain},
                f,
                indent=4,
            )

    def _initialize_population(self):
        """Initializes the population of individuals with random thresholds."""
        self.population = []
        for _ in range(self.pop_size):
            # Individuals store min/max threshold values for each feature for each class
            individual = {}
            for label in self.labels:
                individual[label] = {}
                for feat in self.features:
                    # Generate uniformly random values within the min and max values for this feature
                    f_min, f_max = self.domain[feat]
                    v1 = random.uniform(f_min, f_max)
                    v2 = random.uniform(f_min, f_max)

                    # Each individual starts with the range provided by these random values
                    individual[label][feat] = [min(v1, v2), max(v1, v2)]
            self.population.append(individual)

    def _predict_single(self, thresholds, x):
        """Predicts the class label for a single set of features."""

        # Store the current best label and the corresponding max score
        best_label = self.labels[0]
        max_score = -float("inf")

        # Loop through each label and threshold dictionary pair
        for label, threshold in thresholds.items():
            score = 0
            # Loop through each feature and value pair from the input data
            for feat, val in x.items():
                # Get the threshold min and max
                threshold_min, threshold_max = threshold[feat]

                # Score one point for being within the threshold
                if threshold_min <= val <= threshold_max:
                    score += 1

                # Otherwise, provide a negative score based on the distance to the closest threshold value
                else:
                    # Get possible range of values for this feature and ensure it's nonzero to avoid dividing by zero
                    domain_range = self.domain[feat][1] - self.domain[feat][0]
                    if domain_range > 0:
                        # Penalize this class based on the relative distance to the threshold boundaries
                        dist = (
                            threshold_min - val
                            if val < threshold_min
                            else val - threshold_max
                        )
                        score -= dist / domain_range

            # Update the best label and max score if this class did better than the previously best class
            if score > max_score:
                max_score = score
                best_label = label

        return best_label

    def _fitness(self, individual, X, y):
        """Calculates fitness as the average number of correct predictions."""
        correct = 0
        for features, expected_label in zip(X, y):
            if self._predict_single(individual, features) == expected_label:
                correct += 1

        return correct / len(y)

    def _tournament_selection(self, fitness_scores, k=3, p=0.8):
        """Returns one individual from a random set of k individuals."""

        # Get up to k individuals (less if there aren't at least k in the set)
        tournament = random.sample(fitness_scores, min(k, len(fitness_scores)))

        # Sort by fitness score from highest to lowest
        tournament.sort(key=lambda item: item[1], reverse=True)

        # Generate the geometric probability distribution for selecting an individual
        prob_ranges = [
            (0.0, p)
            if i == 0
            else (1 - (1 - p) ** i, 1.0)
            if i == (k - 1)
            else (1 - (1 - p) ** i, 1 - (1 - p) ** (i + 1))
            for i in range(k)
        ]

        # Generate a uniform random value in [0, 1] then find the correct individual to return
        random_prob = random.uniform(0.0, 1.0)
        individual_index = 0
        for i in range(k):
            if prob_ranges[i][0] <= random_prob <= prob_ranges[i][1]:
                individual_index = i
                break

        # Return the selected individual
        return copy.deepcopy(tournament[individual_index][0])

    def _crossover(self, parent1, parent2):
        """Generates an offspring that is a mix of its parents."""

        # If not within the crossover rate, return one parent at random
        if random.random() > self.crossover_rate:
            return copy.deepcopy(parent1 if random.random() > 0.5 else parent2)

        # Generate the child individual as a random selection of thresholds from each parent
        child = {}
        for label in self.labels:
            child[label] = {}
            for feat in self.features:
                # Inherit threshold values for this feature for this class with a 50/50 chance of parent
                child[label][feat] = copy.deepcopy(
                    parent1[label][feat]
                    if random.random() > 0.5
                    else parent2[label][feat]
                )
        return child

    def _mutate(self, child):
        """Mutates a child's threshold values."""

        # Iterate over each feature thresholds for each class
        for label in self.labels:
            for feat in self.features:
                # Check if mutation should occur
                if random.random() < self.mutation_rate:
                    # Get the range of values for this feature
                    f_min, f_max = self.domain[feat]
                    domain_range = f_max - f_min

                    # Add or subtract up to 10% of the overall feature range for the min and max
                    child[label][feat][0] += (
                        random.uniform(-self.mutation_range, self.mutation_range)
                        * domain_range
                    )
                    child[label][feat][1] += (
                        random.uniform(-self.mutation_range, self.mutation_range)
                        * domain_range
                    )

                    # Ensure thresholds are still within the min/max feature values
                    child[label][feat][0] = max(
                        f_min, min(f_max, child[label][feat][0])
                    )
                    child[label][feat][1] = max(
                        f_min, min(f_max, child[label][feat][1])
                    )

                    # Ensure the min is less than the max threshold
                    if child[label][feat][1] < child[label][feat][0]:
                        child[label][feat] = [
                            child[label][feat][1],
                            child[label][feat][0],
                        ]
        return child
