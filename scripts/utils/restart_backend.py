#!/usr/bin/env python3
"""
Script to restart the backend server to apply model changes.
"""
import subprocess
import sys
import time

def restart_backend():
    print("Stopping existing backend server...")
    try:
        subprocess.run(["pkill", "-f", "uvicorn"], check=False)
        print("Existing backend processes stopped.")
    except Exception as e:
        print(f"Error stopping backend: {e}")

    print("Starting backend server...")
    try:
        # Start the backend server in the background
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn",
            "main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ], cwd="backend", stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        print("Backend server started. Waiting for server to be ready...")
        time.sleep(5)  # Wait for server to start

        # Check if the server is running
        import requests
        try:
            response = requests.get("http://localhost:8000/health")
            if response.status_code == 200:
                print("✓ Backend server is running and healthy")
            else:
                print(f"⚠ Backend server may not be ready. Status: {response.status_code}")
        except requests.exceptions.RequestException:
            print("⚠ Could not connect to backend server. It may still be starting up.")

        return process

    except Exception as e:
        print(f"Error starting backend: {e}")
        return None

if __name__ == "__main__":
    print("Restarting backend server to apply model changes...")
    restart_backend()
    print("Backend restart initiated. Please wait a few seconds for the server to be fully ready.")