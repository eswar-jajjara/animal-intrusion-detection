#!/bin/bash
# Generate a random secret token and update the .env file

# Check if python is available
if ! command -v python &> /dev/null
then
    echo "python could not be found, please install python to generate a secret token."
    exit
fi

SECRET_TOKEN=$(python -c 'import secrets; print(secrets.token_hex(32))')

echo "Generated Secret Token: $SECRET_TOKEN"

# Create or update the .env file
if [ -f ".env" ]; then
    # If .env exists, update the SECRET_TOKEN value
    if grep -q "^SECRET_TOKEN=" .env; then
        sed -i -e "s/^SECRET_TOKEN=.*/SECRET_TOKEN=$SECRET_TOKEN/" .env
        echo "Updated SECRET_TOKEN in .env file."
    else
        echo "SECRET_TOKEN=$SECRET_TOKEN" >> .env
        echo "Added SECRET_TOKEN to .env file."
    fi
else
    # If .env does not exist, create it from .env.example and update the token
    if [ -f ".env.example" ]; then
        cp .env.example .env
        sed -i -e "s/^SECRET_TOKEN=.*/SECRET_TOKEN=$SECRET_TOKEN/" .env
        echo "Created .env file from .env.example and updated SECRET_TOKEN."
    else
        echo "SECRET_TOKEN=$SECRET_TOKEN" > .env
        echo "Created .env file with new SECRET_TOKEN."
    fi
fi
