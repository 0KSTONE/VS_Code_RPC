import json
import time
import psutil
from pathlib import Path
from pypresence import Presence

CONFIG_FILE = Path(__file__).with_name("presence_config.json")
CHECK_INTERVAL = 900  # seconds

def load_config():
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def get_top_app(apps):
    processes = [p.name().lower() for p in psutil.process_iter()]
    print("Running processes:", processes)  # Debug print
    for app in apps:
        exe = app.get("exe")
        print(f"Checking app: {exe}")  # Debug print
        if exe and exe.lower() in processes:
            print(f"Matched app: {exe}")  # Debug print
            return app
    return None

def main():
    config = load_config()
    client_id = config["client_id"]
    apps = config["apps"]
    RPC = Presence(client_id)
    try:
        RPC.connect()
        print("Connected to Discord RPC.")
    except Exception as e:
        print(f"Failed to connect to Discord RPC: {e}")
        return

    last_app = None

    while True:
        top_app = get_top_app(apps)

        if top_app and (top_app != last_app):
            try:
                print(f"Updating Discord status: {top_app['message']}")
                RPC.update(state=top_app["message"])
            except Exception as e:
                print(f"Failed to update Discord status: {e}")
            last_app = top_app
        elif not top_app and last_app:
            try:
                print("Clearing Discord status.")
                RPC.clear()
            except Exception as e:
                print(f"Failed to clear Discord status: {e}")
            last_app = None

        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
