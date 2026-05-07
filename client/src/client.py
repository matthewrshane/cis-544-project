import os
import random
import requests
import time

# Load environment variables
SERVER_HOSTNAME = os.getenv("SERVER_HOSTNAME", "server")
SERVER_PORT = int(os.getenv("SERVER_PORT", 5000))
MIN_DELAY_BETWEEN_REQUESTS_MS = int(os.getenv("MIN_DELAY_BETWEEN_REQUESTS_MS", 10))
MAX_DELAY_BETWEEN_REQUESTS_MS = int(os.getenv("MAX_DELAY_BETWEEN_REQUESTS_MS", 100))

while True:
    try:
        # Request the / endpoint
        r = requests.get(f"http://{SERVER_HOSTNAME}:{SERVER_PORT}/")

        # Request the /data endpoint
        r = requests.get(f"http://{SERVER_HOSTNAME}:{SERVER_PORT}/data")

        # Try to login
        login = requests.post(
            f"http://{SERVER_HOSTNAME}:{SERVER_PORT}/login",
            json={"username": "admin", "password": "password123"},
        )

    except Exception as e:
        print("Error:", e)

    time.sleep(
        random.uniform(MIN_DELAY_BETWEEN_REQUESTS_MS / 1000, MAX_DELAY_BETWEEN_REQUESTS_MS / 1000)
    )
