import subprocess
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TRACKER_SCRIPT = r"C:\Users\Landon\OneDrive\Desktop\Minecraft\MultiMC\instances\b1.7.33\.minecraft\BalanceTracker\BalanceTracker.py"

print(f"Launching tracker: {TRACKER_SCRIPT}")

if sys.platform == "win32":
    subprocess.Popen(["python", TRACKER_SCRIPT])

else:
    subprocess.Popen(["nohup", "python3", TRACKER_SCRIPT, "&"])

print("Tracker started.")
