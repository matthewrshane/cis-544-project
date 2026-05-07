import glob
import json
import os

from ga import RuleBasedGA
from pathlib import Path
from utils import extract_features, get_label, train_test_split, calculate_accuracy

# Load environment variables
PACKET_CAPTURE_PATH = Path(os.getenv("PACKET_CAPTURE_PATH", "/data/captures"))
TRAINED_MODEL_PATH = Path(os.getenv("TRAINED_MODEL_PATH", "/data/trained_model.json"))
DATASET_PATH = Path(os.getenv("DATASET_PATH", "/data/dataset.json"))
TRAIN_TEST_SPLIT_TRAINING_RATIO = float(
    os.getenv("TRAIN_TEST_SPLIT_TRAINING_RATIO", 0.8)
)

# Load genetic algorithm parameters
POPULATION_SIZE = int(os.getenv("POPULATION_SIZE", 50))
NUM_GENERATIONS = int(os.getenv("NUM_GENERATIONS", 100))
MUTATION_RATE = float(os.getenv("MUTATION_RATE", 0.1))
MUTATION_RANGE = float(os.getenv("MUTATION_RANGE", 0.1))
CROSSOVER_RATE = float(os.getenv("CROSSOVER_RATE", 0.8))
NUM_ELITES = int(os.getenv("NUM_ELITES", 0.3))


def main():
    pcap_filename = str(PACKET_CAPTURE_PATH / "*.pcap")
    files = glob.glob(pcap_filename)

    try:
        with open(DATASET_PATH, "r") as f:
            dataset: list = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        # File doesn't exist or has a problem, reset the dataset
        dataset = []

    # Get the list of already seen files
    seen_files = [data["file"] for data in dataset]

    for f in files:
        # If file was already labelled in the dataset, skip it
        if f in seen_files:
            continue

        # Extract features from this file
        features = extract_features(f)

        # Ignore the file if all features are 0 (likely no packets captured)
        if all([f == 0 for f in features.values()]):
            continue

        # Ask for input to label this file
        print(f"Analyzing {f}...")
        print(json.dumps(features, indent=4))
        traffic_type = get_label()
        print("-" * 40)
        print()

        dataset.append(
            {
                "file": f,
                "features": features,
                "label": traffic_type.name,
            }
        )

    # Save the dataset so future training doesn't need to relabel this data
    with open(DATASET_PATH, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=4)

    # Convert dataset into distinct features (X) and labels (y)
    X = [record["features"] for record in dataset]
    y = [record["label"] for record in dataset]

    # Split X and y into training and testing values
    X_train, y_train, X_test, y_test = train_test_split(
        X, y, training_size=TRAIN_TEST_SPLIT_TRAINING_RATIO
    )

    # Initialize the genetic algorithm
    model = RuleBasedGA(
        pop_size=POPULATION_SIZE,
        generations=NUM_GENERATIONS,
        mutation_rate=MUTATION_RATE,
        mutation_range=MUTATION_RANGE,
        crossover_rate=CROSSOVER_RATE,
        num_elites=NUM_ELITES,
    )

    # Train the model
    print(f"Training the genetic model ({len(X_train)} samples)...")
    model.fit(X_train, y_train)

    # Evaluate the model on the test split
    print(f"Testing the model results ({len(X_test)} samples)...")
    predictions = model.predict(X_test)
    accuracy = calculate_accuracy(predictions, y_test)

    # Print accuracy of model
    print(f"Model accuracy on testing split: {(accuracy * 100):.2f}%")

    # Save the learned rules for the analysis script
    model.save_trained_model(TRAINED_MODEL_PATH)


if __name__ == "__main__":
    main()
