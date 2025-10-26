#!/usr/bin/env python3
"""
Setup script for the matching platform
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def main():
    print("🚀 Setting up Requirement-to-Service-Provider Matching Platform")
    print("=" * 60)
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {python_version.major}.{python_version.minor}")
        return False
    
    print(f"✅ Python version check passed: {python_version.major}.{python_version.minor}")
    
    # Install dependencies
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        return False
    
    # Create .env file if it doesn't exist
    env_file = Path(".env")
    if not env_file.exists():
        print("📝 Creating .env file...")
        env_content = """# Environment Configuration
NODE_ENV=development
HOST=0.0.0.0
PORT=8000
RELOAD=true
LOG_LEVEL=info

# Database Configuration (SQLite by default)
DATABASE_URL=sqlite:///./matching_platform.db

# JWT Configuration (if implementing authentication)
JWT_SECRET=your_jwt_secret_key_here
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30

# CORS Configuration
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]

# Matching Engine Configuration
DEFAULT_SKILL_MATCH_WEIGHT=0.6
DEFAULT_LOCATION_MATCH_WEIGHT=0.2
DEFAULT_BUDGET_COMPATIBILITY_WEIGHT=0.2
"""
        with open(".env", "w") as f:
            f.write(env_content)
        print("✅ .env file created")
    else:
        print("✅ .env file already exists")
    
    # Seed the database
    if not run_command("python seed_database.py", "Seeding database with sample data"):
        print("⚠️  Database seeding failed. You can run it manually later with: python seed_database.py")
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Start the API server: python run.py")
    print("2. Open http://localhost:8000 in your browser")
    print("3. Check the API documentation at http://localhost:8000/docs")
    print("\n🔧 Available commands:")
    print("  python run.py                    - Start the API server")
    print("  python seed_database.py          - Seed database with sample data")
    print("  pytest                          - Run tests")
    print("  python -m uvicorn main:app --reload - Start with auto-reload")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
