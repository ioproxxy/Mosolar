#!/usr/bin/env bash
# Build script for Render deployment

set -o errexit  # exit on error

pip install --upgrade pip
pip install -r requirements.txt

# Initialize database if needed
python -c "
from app import app, db
import models
with app.app_context():
    db.create_all()
    print('Database tables created successfully')
"

echo "Build completed successfully"