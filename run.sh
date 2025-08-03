#!/bin/bash

# Generate sample data if the database doesn't exist
if [ ! -f app_analytics.db ]; then
    echo "Generating sample data..."
    python scripts/generate_sample_data.py
fi

# Run the application
python main.py