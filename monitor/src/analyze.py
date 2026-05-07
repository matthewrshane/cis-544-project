import glob
import json
import os
import time

from ga import RuleBasedGA
from pathlib import Path
from utils import extract_features

# Load environment variables
PACKET_CAPTURE_PATH = Path(os.getenv("PACKET_CAPTURE_PATH", "/data/captures"))
TRAINED_MODEL_PATH = Path(os.getenv("TRAINED_MODEL_PATH", "/data/trained_model.json"))
DELAY_BETWEEN_CHECKING_FILES_SECONDS = int(os.getenv("DELAY_BETWEEN_CHECKING_FILES_SECONDS", 1))
MONITOR_LOG_FILE = Path(os.getenv("MONITOR_LOG_FILE", "/data/logs/monitor.csv"))


def main():
    # Load the trained model
    model = RuleBasedGA()
    model.load_trained_model(TRAINED_MODEL_PATH)

    # Store the set of already seen files
    pcap_filename = str(PACKET_CAPTURE_PATH / "*.pcap")
    seen = set(glob.glob(pcap_filename))

    # Ensure the log file directory exists
    MONITOR_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    while True:
        # Load all PCAP files
        files = glob.glob(pcap_filename)

        for f in files:
            # Skip this file if already seen
            if f in seen:
                continue

            # Otherwise, mark this file as seen
            seen.add(f)

            # Extract features and predict the class
            features = extract_features(f)
            prediction = model.predict(features)

            # Print current file results
            print(f"Analyzing {f}...")
            print(json.dumps(features, indent=4))
            print("Classification:", prediction)
            print("-" * 40)
            print()

        # Wait before checking files again
        time.sleep(DELAY_BETWEEN_CHECKING_FILES_SECONDS)


if __name__ == "__main__":
    main()
