import random
import statistics

from collections import defaultdict
from enum import Enum
from scapy.all import rdpcap
from scapy.layers.inet import TCP
from scapy.packet import Raw


class TrafficType(Enum):
    NORMAL = 1
    PORT_SCAN = 2
    BRUTE_FORCE = 3
    SYN_FLOOD = 4


def extract_features(pcap_file):
    # Read packets and ensure they have the time attribute
    pkts = rdpcap(pcap_file)
    pkts = [p for p in pkts if hasattr(p, "time")]

    # Exit early if no packets were captured
    if len(pkts) == 0:
        return {
            "packet_rate": 0.0,
            "syn_ratio": 0.0,
            "unique_dst_ports": 0,
            "connection_attempt_rate": 0.0,
            "avg_connections_per_dst_port": 0.0,
            "packet_rate_stddev": 0.0,
            "login_request_rate": 0.0,
            "login_fail_ratio": 0.0,
            "credential_variation": 0.0,
        }

    # Get packet times and calculate total overall duration
    times = [p.time for p in pkts]
    duration = max(times) - min(times) if len(times) > 1 else 1e-6

    # Calculate the number of packets per second captured
    packet_rate = len(pkts) / duration

    # Calculate how many total TCP and specifically SYN packets were captured
    tcp_pkts = [p for p in pkts if TCP in p]
    syn_pkts = [p for p in tcp_pkts if p[TCP].flags & 0x02]

    # Calculate the ratio of SYN packets to total TCP
    syn_ratio = len(syn_pkts) / len(tcp_pkts) if tcp_pkts else 0

    # Count the number of unique destination ports captured
    dst_ports = [p[TCP].dport for p in tcp_pkts]
    unique_dst_ports = len(set(dst_ports))

    # Calculate the number of SYN packets captured per second
    connection_attempt_rate = len(syn_pkts) / duration

    # Calculate the average number of connections captured per destination port
    avg_connections_per_dst_port = (
        len(syn_pkts) / unique_dst_ports if unique_dst_ports > 0 else 0
    )

    # Calculate the standard deviation of the packet rate
    buckets = defaultdict(int)
    for p in pkts:
        t = int(p.time)
        buckets[t] += 1

    counts = list(buckets.values())
    packet_rate_stddev = statistics.pstdev(counts) if len(counts) > 1 else 0

    # Store values for brute-force related features
    login_requests = 0
    login_fails = 0
    payloads = []

    for p in tcp_pkts:
        if Raw in p:
            try:
                # Decode the raw payload of each packet
                data = bytes(p[Raw]).decode(errors="ignore")

                # Count login attempts and log their payload (attempted credentials)
                if "POST /login" in data:
                    login_requests += 1
                    payloads.append(data)

                # Count failed login attempts
                if "fail" in data or "fail\n" in data:
                    login_fails += 1

            except (UnicodeDecodeError, AttributeError):
                # Ignore issues with parsing this packet
                continue
            except Exception as e:
                # Catch any other unexpected errors
                print(
                    f"Unexpected error when parsing packets for brute force features: {e}"
                )

    # Calculate the number of login requests per second
    login_request_rate = login_requests / duration

    # Calculate the ratio of failed login attempts to total login requests
    login_fail_ratio = login_fails / login_requests if login_requests > 0 else 0

    # Calculate the ratio of unique payloads to total payloads
    credential_variation = len(set(payloads)) / len(payloads) if payloads else 0

    return {
        "packet_rate": float(packet_rate),
        "syn_ratio": float(syn_ratio),
        "unique_dst_ports": int(unique_dst_ports),
        "connection_attempt_rate": float(connection_attempt_rate),
        "avg_connections_per_dst_port": float(avg_connections_per_dst_port),
        "packet_rate_stddev": float(packet_rate_stddev),
        "login_request_rate": float(login_request_rate),
        "login_fail_ratio": float(login_fail_ratio),
        "credential_variation": float(credential_variation),
    }


def get_label():
    correct_entry = False
    while not correct_entry:
        # Print info and ask for input
        print("Possible labels for this traffic:")
        for traffic_type in TrafficType:
            print(f"{traffic_type.value}) {traffic_type.name}")
        label = input("Select a label (number): ")

        try:
            traffic_type = TrafficType(int(label))
            correct_entry = True
        except ValueError:
            print("Invalid input detected!")
            continue

    return traffic_type


def train_test_split(X, y, training_size=0.8):
    # Ensure X and y are the same size
    assert len(X) == len(y)

    # Generate and shuffle list of indices
    indices = list(range(len(X)))
    random.shuffle(indices)

    # Get index to split on and split into train and test values
    split_index = int(len(X) * training_size)
    train_indices = indices[:split_index]
    test_indices = indices[split_index:]

    # Return train and test X and y
    return (
        [X[i] for i in train_indices],
        [y[i] for i in train_indices],
        [X[i] for i in test_indices],
        [y[i] for i in test_indices],
    )


def calculate_accuracy(predicted_labels, expected_labels):
    # Ensure predicted and expected labels are the same size
    assert len(predicted_labels) == len(expected_labels)

    correct = sum(
        1
        for predicted, expected in zip(predicted_labels, expected_labels)
        if predicted == expected
    )
    return correct / len(predicted_labels)