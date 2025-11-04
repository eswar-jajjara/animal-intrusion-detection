#!/bin/bash

# Load environment variables from .env file
if [ -f "../.env" ]; then
  export $(cat ../.env | sed 's/#.*//g' | xargs)
fi

# Change to the cloud directory
cd "../cloud"

# Default values
HOST="0.0.0.0"
PORT=8002

# Parse command-line arguments
while [[ "$#" -gt 0 ]]; do
    case $1 in
        --host)
            HOST="$2"
            shift # past argument
            shift # past value
            ;;
        --port)
            PORT="$2"
            shift # past argument
            shift # past value
            ;;
        *)
            # unknown option
            shift
            ;;
    esac
done

# Run the cloud service with uvicorn
uvicorn main:app --host $HOST --port $PORT
