#!/bin/bash

echo "Starting Movie Analytics Airflow Pipeline..."

cd /mnt/d/movie-analytics-platform

# activate airflow environment
source airflow_env/bin/activate

# start airflow
airflow standalone
