from flask import Flask, request
import threading
import json

app = Flask(__name__)

# Disable default Flask logging
import logging
log = logging.getLogger('werkzeug')
log.disabled = True

# Thread-safe storage
LOCK = threading.Lock()
current_section = []

# Process the current 10-second section
def process_section():
    global current_section
    with LOCK:
        if not current_section:
            return
        section_number = 1  # optional numbering if needed

        # Print only the entries, nothing else
        for entry in current_section:
            print(json.dumps(entry, indent=2))

        # Clear for next batch
        current_section.clear()

# Background timer thread for 10-second sections
def section_timer():
    while True:
        threading.Event().wait(10)
        process_section()

# POST endpoint for Minecraft logs
@app.route("/logs", methods=["POST"])
def log_endpoint():
    global current_section
    data = request.get_json(force=True)
    if not data:
        return {"status": "no data"}, 400

    with LOCK:
        current_section.append(data)
        if len(current_section) > 5:
            current_section.pop(0)

    return {"status": "ok"}, 200

# NEW GET endpoint for CheatUtils ping
@app.route("/status", methods=["GET"])
def status():
    response = {
        "message": "Server alive",
        "entries_in_current_section": len(current_section)
    }
    return json.dumps(response), 200, {"Content-Type": "application/json"}

if __name__ == "__main__":
    # Start timer thread
    timer_thread = threading.Thread(target=section_timer, daemon=True)
    timer_thread.start()

    print("Minecraft AI server running...")
    app.run(host="0.0.0.0", port=5001, debug=False)