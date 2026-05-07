from scapy.all import sniff, wrpcap, conf
import time
import os
from pathlib import Path

# Load environment variables
PACKET_CAPTURE_PATH = Path(os.getenv("PACKET_CAPTURE_PATH", "/data/captures"))
PACKET_CAPTURE_INTERVAL_SECONDS = int(os.getenv("PACKET_CAPTURE_INTERVAL_SECONDS", 10))

# Set up packet capturing
conf.use_pcap = True

def capture_packets(duration):
    """Captures all packets and saves them to files in discrete time intervals."""

    # Sniff packets in duration time increments
    packets = sniff(
        iface="any",
        store=True,
        timeout=duration,
        promisc=True
    )
    
    # Save the packets to a file
    filename = str(PACKET_CAPTURE_PATH / f"capture_{int(time.time())}.pcap")
    wrpcap(filename, packets)
    print(f"Saved {filename}")

def main():
    # Ensure the captures directory exists
    PACKET_CAPTURE_PATH.mkdir(parents=True, exist_ok=True)

    while True:
        capture_packets(PACKET_CAPTURE_INTERVAL_SECONDS)

if __name__ == "__main__":
    main()