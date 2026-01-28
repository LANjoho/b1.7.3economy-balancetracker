import os
import time
from datetime import datetime
from openpyxl import Workbook, load_workbook

# ---------------- CONFIG ----------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BALANCE_FILE = r"c:\Users\Landon\OneDrive\Desktop\Minecraft\MultiMC\instances\b1.7.33\.minecraft\BalanceCache.txt"
LOG_FILE = os.path.join(SCRIPT_DIR, "Balance_log.xlsx")
DEBUG_LOG = os.path.join(SCRIPT_DIR, "tracker_debug.log")
STOP_FILE = os.path.join(SCRIPT_DIR, "stop_tracker.signal")
POLL_INTERVAL = 1  # seconds
FLUSH_INTERVAL = 10  # save Excel every N snapshots
TRACKER_ID = "BalanceTrackerUniqueID_12345"
# ----------------------------------------

# In-memory data
last_seen = {}
log_rows = []
snapshots_since_flush = 0



def debug(msg):
    with open(DEBUG_LOG, "a") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

if os.path.exists(STOP_FILE):
    try:
        os.remove(STOP_FILE)
    except Exception as e:
        debug("Stop file could not be removed; continuing")

try: 
    debug("Tracker starting up")

    def read_balance_file():
        balances = {}
        if not os.path.exists(BALANCE_FILE):
            return balances
        with open(BALANCE_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(',')
                if len(parts) == 2:
                    server, value = parts
                    try:
                        balances[server] = float(value)
                    except ValueError:
                        balances[server] = value
        return balances

    def save_to_excel():
        if os.path.exists(LOG_FILE):
            wb = load_workbook(LOG_FILE)
            sheet = wb.active
            headers = [cell.value for cell in sheet[1]]
        else:
            wb = Workbook()
            sheet = wb.active
            headers = ["timestamp"]
            # include servers from log_rows if available
            all_servers = set()
            for row in log_rows:
                all_servers.update(k for k in row.keys() if k != "timestamp")
            headers.extend(sorted(all_servers))
            sheet.append(headers)

        header_index = {h: i+1 for i, h in enumerate(headers)}

        for row in log_rows:
            sheet_row = [None] * len(headers)
            for key, value in row.items():
                if key not in header_index:
                    headers.append(key)
                    header_index[key] = len(headers)
                    sheet.cell(row=1, column=len(headers)).value = key
                    for r in range(2, sheet.max_row+1):
                        sheet.cell(row=r, column=len(headers)).value = None
                    sheet_row.append(None)
                sheet_row[header_index[key]-1] = value
            sheet.append(sheet_row)

        wb.save(LOG_FILE)
        debug(f"Saved {len(log_rows)} snapshots to Excel")

    def monitor_balance():
        global last_seen, log_rows, snapshots_since_flush
        debug("Balance tracker started")

        while True:
            # Stop signal check
            if os.path.exists(STOP_FILE):
                debug("Stop signal detected")
                
                save_to_excel()
                debug("Tracker exiting gracefully")
                break

            current_balances = read_balance_file()
            timestamp = datetime.now().isoformat()
            changed = False

            for server, value in current_balances.items():
                if server not in last_seen or last_seen[server] != value:
                    last_seen[server] = value
                    changed = True

            if changed:
                snapshot = {"timestamp": timestamp}
                snapshot.update(last_seen)
                log_rows.append(snapshot)
                snapshots_since_flush += 1
                debug(f"Snapshot logged: {snapshot}")

                if snapshots_since_flush >= FLUSH_INTERVAL:
                    save_to_excel()
                    snapshots_since_flush = 0

            time.sleep(POLL_INTERVAL)

    debug("Inside main tracker loop...")
    
except Exception as e:
    with open(DEBUG_LOG, "a") as f:
        f.write(f"[{datetime.now().isoformat()}] ERROR:\n")        


if __name__ == "__main__":
    import os
    from datetime import datetime

    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    DEBUG_LOG = os.path.join(SCRIPT_DIR, "tracker_debug.log")

    with open(DEBUG_LOG, "a") as f:
        f.write(f"[{datetime.now().isoformat()}] Tracker loop started\n")

    monitor_balance()
