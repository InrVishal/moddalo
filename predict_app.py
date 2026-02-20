import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import recovery_companion_v4 as rc

app = Flask(__name__)
CORS(app)  # Enable CORS

@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "status": "online",
        "service": "Revora Prediction API",
        "endpoints": ["POST /predict-risk"]
    })

MODEL_PATH = os.path.join(os.path.dirname(__file__), "recovery_model_v4.pkl")
bundle = None

# Try to load the trained v4 model bundle if it exists
if os.path.exists(MODEL_PATH):
    try:
        with open(MODEL_PATH, "rb") as f:
            bundle = pickle.load(f)
        print(f"[OK] Successfully loaded {MODEL_PATH}")
    except Exception as e:
        print(f"[ERROR] Failed to load model: {e}")
        bundle = None
else:
    print(f"[WARNING] {MODEL_PATH} not found. Ensure it is placed in the same directory.")

def interpret_risk(prob):
    # Interpret risk score similar to what's mapped but directly reading v4 probabilities
    percentage = int(prob * 100)
    
    if percentage >= 70:
        zone = "High"
        message = "Elevated symptoms detected compared to baseline. Please monitor closely."
    elif percentage >= 40:
        zone = "Medium"
        message = "Slight deterioration from earlier readings. Stay hydrated and rest."
    else:
        zone = "Low"
        message = "Symptoms appear stable. You are on track!"

    return {
        "risk_percentage": percentage,
        "zone": zone,
        "message": message
    }

@app.route("/predict-risk", methods=["POST"])
def predict_risk():
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"error": "No JSON payload provided"}), 400
        
        # Merge frontend JSON into a dictionary matching v4's expectation
        patient_data = {
           "disease": data.get("disease", "hip_knee_replacement"),
           "prognosis_class": data.get("prognosis_class", "recoverable"),
           "prognosis_enc": data.get("prognosis_enc", 0),
           "days_since_discharge": data.get("days_since_discharge", 12),
           
           # Raw vitals & daily check-in
           "pain_level": data.get("pain_level", 4),
           "temperature": data.get("temperature", 98.6),
           "heart_rate": data.get("heart_rate", 75),
           "sbp": data.get("sbp", 120),
           "spo2": data.get("spo2", 98),
           "sleep_hours": data.get("sleep_hours", 7.0),
           "fatigue": data.get("fatigue", 3),
           "appetite": data.get("appetite", 5),
           "mobility_score": data.get("mobility_score", 6),
           "swelling": data.get("swelling", 0),
           "medication_adherence": data.get("medication_adherence", 1),
           
           # Baselines/confounders
           "age": data.get("age", 65),
           "bmi": data.get("bmi", 28),
           "comorbidity_count": data.get("comorbidity_count", 2),
           
           # Trend prevs
           "prev_pain_level": data.get("prev_pain_level", 5),
           "prev_mobility_score": data.get("prev_mobility_score", 5),
           "_sick_base": 0
        }

        if bundle is not None:
             # Run patient dictionary through v4's prediction function
             r = rc.predict_risk(bundle, patient_data)
             prob = r.get("risk_probability", 0.0)
        else:
             # Fallback for missing package
             print("[WARNING] Model not loaded, returning mocked response for 0.72")
             prob = 0.72

        response = interpret_risk(prob)
        return jsonify(response), 200

        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

import chatbot_engine

@app.route("/api/chat/diet", methods=["POST"])
def chat_diet():
    data = request.get_json(force=True)
    msg = data.get("message", "")
    
    try:
        reply = chatbot_engine.get_diet_response(msg)
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"reply": f"Sorry, Custom AI temporarily unavailable: {e}"})

@app.route("/api/chat/therapy", methods=["POST"])
def chat_therapy():
    data = request.get_json(force=True)
    msg = data.get("message", "")
    
    try:
        reply = chatbot_engine.get_therapy_response(msg)
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"reply": f"Sorry, Custom AI temporarily unavailable: {e}"})

if __name__ == "__main__":
    app.run(host="localhost", port=5000, debug=True)
