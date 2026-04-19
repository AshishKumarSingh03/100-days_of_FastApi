#!/bin/bash

# Daily Release Script for 100 Days of FastAPI


DAY_NUM=$1

if [ -z "$DAY_NUM" ]; then
    echo "Usage: ./DAILY_RELEASE.sh <day_number>"
    echo "Example: ./DAILY_RELEASE.sh 1"
    exit 1
fi

# Format day number with leading zeros
DAY_NUM=$(printf "%03d" $DAY_NUM)
DAY_FOLDER="days/day-$DAY_NUM"

# Check if day folder exists
if [ ! -d "$DAY_FOLDER" ]; then
    echo "Error: Day folder $DAY_FOLDER does not exist"
    exit 1
fi

# Remove day folder from .gitignore
sed -i "/^days\/day-$DAY_NUM\//d" .gitignore

# Add the day folder to git
git add $DAY_FOLDER

# Commit the changes
git commit -m "Release: Day $DAY_NUM content"

# Push to GitHub
git push origin main

echo "✅ Day $DAY_NUM released successfully!"
