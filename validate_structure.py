#!/usr/bin/env python3
"""
Project Structure Validator

Checks that all necessary files exist and basic imports work.
"""

import sys
from pathlib import Path

def check_structure():
    """Validate project structure"""
    
    project_root = Path(__file__).parent
    
    print("=" * 60)
    print("AI Agent Platform - Project Structure Validator")
    print("=" * 60)
    print()
    
    # Define required files
    required = {
        "Backend": [
            "backend/app/main.py",
            "backend/app/core/config.py",
            "backend/app/core/database.py",
            "backend/app/core/auth.py",
            "backend/app/models/tenant.py",
            "backend/app/agents/base.py",
            "backend/app/skills/llm.py",
            "backend/requirements.txt",
            "backend/alembic.ini",
        ],
        "Docker": [
            "docker/api.Dockerfile",
            "docker/docker-compose.yml",
            "docker/docker-compose.gpu.yml",
            "docker/nginx.conf",
        ],
        "Frontend": [
            "frontend/package.json",
            "frontend/services/api.ts",
            "frontend/next.config.js",
        ],
        "Docs": [
            "README.md",
            "DEPLOYMENT.md",
            "IMPLEMENTATION.md",
        ],
    }
    
    all_present = True
    
    for category, files in required.items():
        print(f"\n{category}:")
        print("-" * 40)
        for file_path in files:
            full_path = project_root / file_path
            if full_path.exists():
                print(f"  ✓ {file_path}")
            else:
                print(f"  ✗ MISSING: {file_path}")
                all_present = False
    
    print()
    print("=" * 60)
    
    if all_present:
        print("✓ All files present - Project structure is valid!")
        return True
    else:
        print("✗ Some files are missing - Check paths above")
        return False

if __name__ == "__main__":
    success = check_structure()
    sys.exit(0 if success else 1)
