"""
Flask API server for Recovery Companion v4
Serves the ML model predictions via REST API
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import os
import sys
import traceback
import tempfile

import whisper  # multilingual speech-to-text

# Import the recovery companion module
import recovery_companion_v4 as rc

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Load model on startup
MODEL_PATH = "recovery_model_v4.pkl"
bundle = None
whisper_model = None

def load_model():
    """Load the trained ML model and Whisper STT model."""
    global bundle, whisper_model
    try:
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, "rb") as f:
                bundle = pickle.load(f)
            print(f"[OK] Model loaded from {MODEL_PATH}")
        else:
            print(f"[ERROR] Model file not found: {MODEL_PATH}")
            print("Please run 'python run.py' first to train the model.")
            sys.exit(1)

        # Load multilingual Whisper model for speech-to-text
        # Use a relatively small model for faster inference
        whisper_model = whisper.load_model("small")
        print("[OK] Whisper STT model loaded (small)")
    except Exception as e:
        print(f"[ERROR] Failed to load model: {e}")
        traceback.print_exc()
        sys.exit(1)

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "model_loaded": bundle is not None,
        "stt_loaded": whisper_model is not None,
    })


@app.route('/api/stt', methods=['POST'])
def stt():
    """
    Speech-to-text endpoint.
    Expects multipart/form-data with field 'audio' containing an audio file.
    Returns: { text: str, language: str }
    """
    try:
        if whisper_model is None:
            return jsonify({"error": "Whisper model not loaded"}), 500

        if "audio" not in request.files:
            return jsonify({"error": "No audio file uploaded (field name 'audio' expected)"}), 400

        audio_file = request.files["audio"]
        if audio_file.filename == "":
            return jsonify({"error": "Empty filename for audio upload"}), 400

        # Save to a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp:
            audio_path = tmp.name
            audio_file.save(audio_path)

        # Let Whisper auto-detect language; returns dict with 'text' and 'language'
        result = whisper_model.transcribe(audio_path, task="transcribe")

        # Clean up temp file
        try:
            os.remove(audio_path)
        except OSError:
            pass

        return jsonify({
            "text": result.get("text", "").strip(),
            "language": result.get("language", None),
        })

    except Exception as e:
        print(f"[ERROR] STT failed: {e}")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict risk for a patient"""
    try:
        data = request.json
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = [
            'disease', 'prognosis_class', 'prognosis_enc',
            'temperature', 'heart_rate', 'sbp', 'spo2',
            'pain_level', 'fatigue', 'sleep_hours', 'appetite',
            'mobility_score', 'swelling', 'medication_adherence',
            'age', 'bmi', 'comorbidity_count', 'days_since_discharge',
            'prev_pain_level', 'prev_mobility_score', '_sick_base'
        ]
        
        missing = [f for f in required_fields if f not in data]
        if missing:
            return jsonify({"error": f"Missing required fields: {missing}"}), 400
        
        # Make prediction using the actual ML model
        result = rc.predict_risk(bundle, data)
        
        return jsonify(result)
        
    except Exception as e:
        print(f"[ERROR] Prediction failed: {e}")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# ── CHAT ENDPOINTS ──

# lazy-import chatbot_engine to avoid startup hang
import importlib

def _get_ce():
    return importlib.import_module('chatbot_engine')

@app.route('/api/chat/diet', methods=['POST'])
def chat_diet():
    try:
        data = request.get_json(force=True)
        msg = data.get('message', '')
        ce = _get_ce()
        reply = ce.get_diet_response(msg)
        return jsonify({'reply': reply})
    except Exception as e:
        traceback.print_exc()
        return jsonify({'reply': f'Error: {e}'}), 500

@app.route('/api/chat/therapy', methods=['POST'])
def chat_therapy():
    try:
        data = request.get_json(force=True)
        msg = data.get('message', '')
        ce = _get_ce()
        reply = ce.get_therapy_response(msg)
        return jsonify({'reply': reply})
    except Exception as e:
        traceback.print_exc()
        return jsonify({'reply': f'Error: {e}'}), 500

@app.route('/predict-risk', methods=['POST'])
def predict_risk():
    """Simplified predict-risk endpoint for the daily check-in form."""
    try:
        data = request.get_json(force=True)
        pain = data.get('pain_level', 5)
        temp = data.get('temperature', 98.6)
        swelling = data.get('swelling', 0)
        fatigue = data.get('fatigue', 5)
        sleep_h = data.get('sleep_hours', 7)
        sbp = data.get('sbp', 120)
        appetite = data.get('appetite', 5)

        # Simple risk score formula (0-1 range)
        raw = (
            (pain / 10) * 0.30 +
            (max(0, temp - 98.6) / 4) * 0.20 +
            swelling * 0.15 +
            (fatigue / 10) * 0.15 +
            (max(0, 8 - sleep_h) / 8) * 0.10 +
            (max(0, sbp - 130) / 60) * 0.05 +
            (max(0, 5 - appetite) / 5) * 0.05
        )
        raw = min(max(raw, 0.0), 1.0)

        if raw >= 0.60:
            zone, label, msg = 'High', 'HIGH RISK', 'Please consult your doctor soon.'
        elif raw >= 0.30:
            zone, label, msg = 'Medium', 'MEDIUM RISK', 'Monitor your symptoms closely.'
        else:
            zone, label, msg = 'Low', 'LOW RISK', 'Stable. You are on track!'

        risk_flags = []
        if swelling: risk_flags.append('Swelling present')
        if temp > 100.4: risk_flags.append('Fever')
        if pain >= 7: risk_flags.append('High pain')

        return jsonify({
            'zone': zone,
            'risk_label': label,
            'risk_percentage': int(raw * 100),
            'raw_probability': round(raw, 4),
            'message': msg,
            'risk_flags': risk_flags
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/extract', methods=['POST'])
def extract():
    """
    Extract clinical parameters from natural language text
    This is a placeholder - in production, you'd use Claude API or similar
    """
    try:
        text = request.json.get('text', '')
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        # For now, return a simple extraction
        # In production, integrate with Claude API or other NLP service
        return jsonify({
            "error": "NLP extraction should be done client-side or via Claude API",
            "message": "Please use the frontend's NLP extraction or integrate Claude API"
        }), 501
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  Recovery Companion v4 — API Server")
    print("="*60 + "\n")
    
    load_model()
    
    print("\n[OK] Starting Flask server on http://localhost:5000")
    print("[INFO] API endpoints:")
    print("  GET  /health          - Health check")
    print("  POST /api/predict     - Predict patient risk")
    print("  POST /api/extract     - Extract clinical params (placeholder)\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
