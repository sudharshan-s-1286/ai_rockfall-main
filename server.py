
import os
import json
import logging
import datetime
import cv2
import time
import pandas as pd
import numpy as np
from flask import Flask, send_from_directory, request, jsonify, Response
from src.ai_model_manager import pipeline
from src.camera_handler import camera
from arduino.arduino_controller import arduino

app = Flask(__name__, static_folder='frontend/public', static_url_path='')

# Basic In-Memory Store
WORKERS = []
ADMIN_LOGS = []

# Load Data from CSV
EVENTS = []
CSV_PATH = os.path.join("data", "landslides.csv")

def load_events():
    global EVENTS
    if os.path.exists(CSV_PATH):
        try:
            df = pd.read_csv(CSV_PATH)
            events_list = []
            for _, row in df.iterrows():
                ltype = str(row.get('landslide_type', '')).lower()
                if 'rockfall' in ltype:
                    events_list.append({
                        "cam_id": row.get('location', 'Unknown'),
                        "timestamp": row.get('date', '2022-01-01'),
                        "severity": row.get('landslide_size', 'Medium'),
                        "details": row.to_dict()
                    })
            EVENTS = sorted(events_list, key=lambda x: str(x['timestamp']), reverse=True)
            print(f"Loaded {len(EVENTS)} Rockfall events from {CSV_PATH}")
        except Exception as e:
            print(f"Error loading CSV: {e}")
    else:
        print(f"CSV not found at {CSV_PATH}")

load_events()

# --- Routes ---

@app.route('/')
def home():
    return send_from_directory('frontend/public', 'index_workers.html')

@app.route('/create_worker.html')
def create_worker_page():
    return send_from_directory('frontend/public', 'create_worker.html')

# --- API ---

@app.route('/api/workers/current', methods=['GET'])
def get_workers():
    if not WORKERS:
        dummy = {
            "worker_id": "W-001",
            "password_plain": "secret123",
            "last_lat": 20.5937,
            "last_lng": 78.9629
        }
        return jsonify({"workers": [dummy]})
    return jsonify({"workers": WORKERS})

@app.route('/api/workers', methods=['POST'])
def add_worker():
    data = request.json
    worker_id = data.get('worker_id')
    password = data.get('password')
    if not worker_id:
        return jsonify({"error": "Worker ID required"}), 400
    if any(w['worker_id'] == worker_id for w in WORKERS):
        return jsonify({"error": "Duplicate worker"}), 409
    new_worker = {
        "worker_id": worker_id,
        "password_plain": password,
        "last_lat": None,
        "last_lng": None
    }
    WORKERS.append(new_worker)
    return jsonify({"success": True})

@app.route('/api/events', methods=['GET'])
def get_events():
    return jsonify({"events": EVENTS})

@app.route('/api/admin/activity', methods=['GET', 'POST'])
def admin_activity():
    if request.method == 'POST':
        data = request.json
        action = data.get('action')
        details = data.get('details')
        entry = {
            "action": action,
            "details": json.dumps(details) if details else "{}",
            "timestamp": datetime.datetime.now().isoformat()
        }
        ADMIN_LOGS.insert(0, entry)
        return jsonify({"success": True})
    else:
        return jsonify({"activities": ADMIN_LOGS})

# --- Arduino Control ---

# --- Camera Control Endpoints ---

@app.route('/api/camera/status', methods=['GET'])
def camera_status():
    """Get current camera status."""
    status = camera.get_status()
    return jsonify(status)

@app.route('/api/camera/start', methods=['POST'])
def camera_start():
    """Start the camera stream."""
    result = camera.start_camera()
    ADMIN_LOGS.insert(0, {
        "action": "CAMERA_START",
        "details": json.dumps(result),
        "timestamp": datetime.datetime.now().isoformat()
    })
    return jsonify(result)

@app.route('/api/camera/stop', methods=['POST'])
def camera_stop():
    """Stop the camera stream."""
    result = camera.stop_camera()
    ADMIN_LOGS.insert(0, {
        "action": "CAMERA_STOP",
        "details": json.dumps(result),
        "timestamp": datetime.datetime.now().isoformat()
    })
    return jsonify(result)

# --- Arduino Control Endpoints ---

@app.route('/api/arduino/alert', methods=['POST'])
def trigger_alert():
    print("ALERT TRIGGERED BY USER")
    success = arduino.turn_on_alert()
    status = f"Arduino ALERT ON (Port: {arduino.port})" if success else "Simulation Mode (No Arduino)"
    
    ADMIN_LOGS.insert(0, {
        "action": "USER_HARDWARE_ALERT",
        "details": json.dumps({"status": status}),
        "timestamp": datetime.datetime.now().isoformat()
    })
    return jsonify({"success": success, "status": status})

@app.route('/api/arduino/stop', methods=['POST'])
def stop_alert():
    print("ALERT STOPPED BY USER")
    success = arduino.disconnect()
    status = "Arduino ALERT OFF & Disconnected" if success else "Simulation Mode (No Arduino)"

    ADMIN_LOGS.insert(0, {
        "action": "USER_HARDWARE_STOP",
        "details": json.dumps({"status": status}),
        "timestamp": datetime.datetime.now().isoformat()
    })
    return jsonify({"success": success, "status": status})

# --- AI Pipeline ---

@app.route('/api/ai/analyze', methods=['POST'])
def analyze_image():
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    
    file = request.files['image']
    temp_path = os.path.join("outputs", "diagnostic_temp.png")
    os.makedirs("outputs", exist_ok=True)
    file.save(temp_path)

    # Run 6-stage pipeline
    results = pipeline.run_pipeline(temp_path)

    # Note: Arduino ONLY activates during HIGH risk, but user must click the button on UI.
    # The requirement says: "When final predicted risk level = HIGH: Show an “ALERT” button. When user clicks ALERT: Send a signal to Arduino"
    # So we don't auto-trigger here, we just return the risk level.

    ADMIN_LOGS.insert(0, {
        "action": "AI_IMAGE_DIAGNOSTIC",
        "details": json.dumps({"risk": results.get("risk_level"), "score": results.get("risk_score")}),
        "timestamp": datetime.datetime.now().isoformat()
    })

    return jsonify(results)

@app.route('/video_feed')
def video_feed():
    """Video streaming route. Put this in the src attribute of an img tag."""
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

def gen_frames():
    """Video streaming generator function."""
    while True:
        # Get raw frame
        frame = camera.read_frame()
        if frame is None:
            # If camera not active or failed, yield a blank or waiting frame?
            # Or just wait a bit and retry
            # Create a black frame with text
            blank = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(blank, "Waiting for Camera...", (200, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            _, buffer = cv2.imencode('.jpg', blank)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(0.5) # Don't spin too fast if off
            continue

        # Process Frame (Draws annotations in-place or returns new)
        # pipeline.process_frame modifies the frame and returns (img, results)
        processed_img, _ = pipeline.process_frame(frame)
        
        # Encode
        ret, buffer = cv2.imencode('.jpg', processed_img)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

if __name__ == '__main__':
    print("Starting Rockfall Admin Server at http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
