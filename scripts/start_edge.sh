#!/bin/bash

# Load environment variables from .env file
if [ -f "../.env" ]; then
  export $(cat ../.env | sed 's/#.*//g' | xargs)
fi

# Change to the edge directory
cd "../edge"

# Run the edge script with all passed arguments
python edge.py "$@"
