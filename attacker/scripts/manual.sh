#!/bin/sh

# Configure file paths
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
LOG_FILE=${LOG_FILE:-/data/logs/attacker.csv}

# Define function to log timestamp, event, and start/end
log_event() {
    # Define timestamp using %s for seconds and %3N for the first 3 digits of ns (which is ms)
    local timestamp=$(date +%s%3N)
    echo "$timestamp, $1, $2" >> "$LOG_FILE"
}

# Ensure the log directory exists
mkdir -p "$(dirname "${LOG_FILE}")"

# Continually ask for the next input
while true; do
    echo
    echo "===== Manual Attacker Control Options ====="
    echo "1) Run port scan"
    echo "2) Launch brute-force attack"
    echo "3) Launch SYN flood attack"
    echo
    echo "Type 'exit' or 'q' to quit."
    printf "> "

    # Read the input into choice and exit on EOF (Ctrl + D)
    if ! read choice; then
        echo "Input closed. Exiting..."
        break
    fi

    # Switch on the choice entered and run the desired script or exit
    case "$choice" in
        1)
            echo "Running port scan..."
            log_event "port_scan" "START"
            "$SCRIPT_DIR/port_scan.sh"
            log_event "port_scan" "END"
            ;;
        2)
            echo "Launching brute-force login attack..."
            log_event "brute_force" "START"
            "$SCRIPT_DIR/brute_force.sh"
            log_event "brute_force" "END"
            ;;
        3)
            echo "Launching SYN Flood attack..."
            log_event "syn_flood" "START"
            "$SCRIPT_DIR/syn_flood.sh"
            log_event "syn_flood" "END"
            ;;
        exit|q|quit)
            echo "Exiting..."
            break
            ;;
        *)
            echo "Invalid option."
            ;;
    esac

    # Sleep for one second to let scripts finish their output cleanly
    sleep 1
done