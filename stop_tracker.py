import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STOP_FILE = os.path.join(SCRIPT_DIR, "stop_tracker.signal")

with open(STOP_FILE, "w") as f:
    f.write("stop")

print("Stop signal created.")
