#!/bin/sh

# Configure file paths
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
LOG_FILE=${LOG_FILE:-/data/logs/attacker.csv}

# Configure chances to perform each attack per round
PORT_SCAN_CHANCE=${PORT_SCAN_CHANCE:-50}
BRUTE_FORCE_CHANCE=${BRUTE_FORCE_CHANCE:-30}
SYN_FLOOD_CHANCE=${SYN_FLOOD_CHANCE:-20}

# Configure max delay in seconds between attack rounds
MIN_DELAY_BETWEEN_ATTACKS=${MIN_DELAY_BETWEEN_ATTACKS:-5}
MAX_DELAY_BETWEEN_ATTACKS=${MAX_DELAY_BETWEEN_ATTACKS:-15}
MIN_DELAY_BETWEEN_ROUNDS=${MIN_DELAY_BETWEEN_ROUNDS:-10}
MAX_DELAY_BETWEEN_ROUNDS=${MAX_DELAY_BETWEEN_ROUNDS:-60}

# Define function to log timestamp, event, and start/end
log_event() {
    # Define timestamp using %s for seconds and %3N for the first 3 digits of ns (which is ms)
    local timestamp=$(date +%s%3N)
    echo "$timestamp, $1, $2" >> "$LOG_FILE"
}

# Ensure the log directory exists
mkdir -p "$(dirname "${LOG_FILE}")"

echo "Beginning to attack $TARGET_HOST:$TARGET_PORT..."

while true; do
    # Shuffle order of each script
    ATTACK_SCRIPTS=$(echo "./scripts/port_scan.sh
                           ./scripts/brute_force.sh
                           ./scripts/syn_flood.sh" | shuf)
    
    echo "Starting new attack round..."
    
    for script in $ATTACK_SCRIPTS; do
        # Generate a random number [1 - 100]
        RND=$(( (RANDOM % 100) + 1 ))
        
        # Set CHANCE variable to the corresponding attack type chance based
        # on if the attack names are in this script variable
        case "$script" in
            *port_scan*)   CHANCE=$PORT_SCAN_CHANCE ;;
            *brute_force*) CHANCE=$BRUTE_FORCE_CHANCE ;;
            *syn_flood*)   CHANCE=$SYN_FLOOD_CHANCE ;;
        esac
        
        # Execute the script if the random number <= chance
        if [ $RND -le $CHANCE ]; then
            # Get the name of this attack
            attack_name=$(basename "$script" .sh)

            log_event "$attack_name" "START"
            $script
            log_event "$attack_name" "END"

            # Sleep for a random number of seconds in [MIN_DELAY_BETWEEN_ROUNDS, MAX_DELAY_BETWEEN_ROUNDS]
            RANDOM_DELAY=$(( (RANDOM % MAX_DELAY_BETWEEN_ROUNDS) + MIN_DELAY_BETWEEN_ROUNDS ))
            sleep $RANDOM_DELAY
        fi
    done
    
    # Sleep for a random number of seconds in [MIN_DELAY_BETWEEN_ATTACKS, MAX_DELAY_BETWEEN_ATTACKS]
    RANDOM_DELAY=$(( (RANDOM % MAX_DELAY_BETWEEN_ATTACKS) + MIN_DELAY_BETWEEN_ATTACKS ))
    echo "Attack round completed, sleeping for $RANDOM_DELAY seconds..."
    sleep $RANDOM_DELAY
done