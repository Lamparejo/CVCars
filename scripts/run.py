#!/usr/bin/env python3
"""
Wrapper script to run the Vehicle Tracking System with proper environment.
"""
import os
import sys
import subprocess

def main():
    """Run the main script with the virtual environment Python."""
    # Get the directory of this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Path to the virtual environment Python
    venv_python = os.path.join(script_dir, '.venv', 'bin', 'python')
    
    # Check if virtual environment exists
    if not os.path.exists(venv_python):
        print("Error: Virtual environment not found!")
        print("Run: python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt")
        sys.exit(1)
    
    # Path to the main script
    main_script = os.path.join(script_dir, 'main.py')
    
    # Run the main script with the virtual environment Python
    cmd = [venv_python, main_script] + sys.argv[1:]
    
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error: Failed to execute the system: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nExecution interrupted by user")
        sys.exit(0)

if __name__ == "__main__":
    main()
