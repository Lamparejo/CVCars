#!/usr/bin/env python3
"""
Script to run the Streamlit dashboard for the Traffic Analysis System.
"""
import subprocess
import sys
import os

def main():
    """Runs the Streamlit dashboard."""
    print("Starting Traffic Analysis System dashboard...")
    
    # Project directory (parent of scripts directory)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    
    # Path to the virtual environment Python
    venv_python = os.path.join(project_dir, '.venv', 'bin', 'python')
    
    # Path to the dashboard
    dashboard_script = os.path.join(project_dir, 'src', 'dashboard', 'app.py')
    
    # Check if the file exists
    if not os.path.exists(dashboard_script):
        print(f"Error: Dashboard file not found: {dashboard_script}")
        print(f"Looking in: {project_dir}")
        sys.exit(1)
    
    # Check if the venv Python exists
    if not os.path.exists(venv_python):
        print(f"Warning: Virtual environment Python not found: {venv_python}")
        print("TIP: Use: python -m venv .venv && source .venv/bin/activate")
        venv_python = sys.executable  # Use current Python as fallback
    
    # Command to run Streamlit
    cmd = [venv_python, '-m', 'streamlit', 'run', dashboard_script, '--server.port', '8501']
    
    try:
        print("Dashboard will open at: http://localhost:8501")
        print("Press Ctrl+C to stop the server")
        print("-" * 50)
        
        # Change to project directory before running
        os.chdir(project_dir)
        subprocess.run(cmd, check=True)
    
    except subprocess.CalledProcessError as e:
        print(f"Error running dashboard: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nDashboard interrupted by user")
        sys.exit(0)


if __name__ == "__main__":
    main()
