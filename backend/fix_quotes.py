#!/usr/bin/env python3
"""Fix escaped quotes in Python files"""

import sys
from pathlib import Path

def fix_file(filepath):
    """Fix escaped quotes in a Python file"""
    content = filepath.read_text()
    
    # Replace all " with " and ' with '
    fixed = content.replace('\"', '"').replace("\'", "'")
    
    if fixed != content:
        filepath.write_text(fixed)
        return True
    return False

if __name__ == "__main__":
    backend_path = Path(__file__).parent
    fixed_count = 0
    
    for py_file in backend_path.rglob("*.py"):
        if fix_file(py_file):
            print(f"Fixed: {py_file.name}")
            fixed_count += 1
    
    print(f"\nTotal files fixed: {fixed_count}")
