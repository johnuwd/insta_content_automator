# File: src/utils/history.py
import json
import os

HISTORY_FILE = "history.json"

def load_history():
    """Loads the list of previously used topics."""
    if not os.path.exists(HISTORY_FILE):
        return []
    
    try:
        with open(HISTORY_FILE, "r") as f:
            data = json.load(f)
            return data.get("used_topics", [])
    except Exception:
        return []

def save_topic(topic):
    """Saves a new topic to the history file."""
    history = load_history()
    
    if topic not in history:
        history.append(topic)
        
        with open(HISTORY_FILE, "w") as f:
            json.dump({"used_topics": history}, f, indent=4)