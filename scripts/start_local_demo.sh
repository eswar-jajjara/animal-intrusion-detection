#!/bin/bash

# This script is for running all services on a single local machine for demo purposes.
# It should be run from the root of the project directory.
# On Windows, it's recommended to use Git Bash or another bash-compatible shell.

# Ensure we are in the scripts directory
cd "$(dirname "$0")"

# Generate secret token if .env file doesn't exist
if [ ! -f "../.env" ]; then
    echo "Generating .env file..."
    ./generate_keys.sh
fi

# Function to clean up background processes on exit
cleanup() {
    echo "\nShutting down services..."
    kill $CLOUD_PID $FOG_PID
    exit
}

trap cleanup INT TERM

# Start Cloud Service
./start_cloud.sh &
CLOUD_PID=$!
echo "Cloud service started with PID: $CLOUD_PID"

sleep 5 # Give the cloud service a moment to start

# Start Fog Service
./start_fog.sh &
FOG_PID=$!
echo "Fog service started with PID: $FOG_PID"

sleep 5 # Give the fog service a moment to start

# Start Edge Service in the foreground
# The edge will connect to the fog service on localhost
./start_edge.sh --role edge --fog-host http://127.0.0.1:8001

# Wait for all background processes to finish (which they won't, until cleanup)
wait
