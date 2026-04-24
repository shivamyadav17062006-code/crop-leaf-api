import os
import subprocess
import sys
import time

PORT = 5001

def kill_port_process(port):
    print(f"🔍 Checking for existing processes on port {port}...")
    try:
        # Find PIDs using the port
        result = subprocess.check_output(["lsof", "-t", f"-i:{port}"])
        pids = result.decode().strip().split("\n")
        
        for pid in pids:
            if pid:
                print(f"🛑 Killing existing server process (PID: {pid})...")
                subprocess.run(["kill", "-9", pid])
        
        # Give it a second to release the port
        time.sleep(1)
    except subprocess.CalledProcessError:
        print("✅ Port is clear. No old server found.")
    except Exception as e:
        print(f"⚠️ Warning during cleanup: {e}")

def start_server():
    print(f"🚀 Starting AI Farm Advisor on http://localhost:{PORT}...")
    try:
        # Run the app.py in a way that stays in the terminal
        subprocess.run([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user.")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

if __name__ == "__main__":
    kill_port_process(PORT)
    start_server()
