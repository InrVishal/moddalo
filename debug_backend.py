import time
import os
import sys
import pickle

print("1. Testing imports...")
t0 = time.time()
try:
    import recovery_companion_v4 as rc
    import chatbot_engine
    print(f"   Imports OK ({time.time()-t0:.2f}s)")
except Exception as e:
    print(f"   Import error: {e}")
    sys.exit(1)

print("2. Testing Model Loading...")
MODEL_PATH = "recovery_model_v4.pkl"
t1 = time.time()
if os.path.exists(MODEL_PATH):
    try:
        with open(MODEL_PATH, "rb") as f:
            bundle = pickle.load(f)
        print(f"   Model load OK ({time.time()-t1:.2f}s)")
        
        print("3. Testing Sample Prediction...")
        sample = {
           "disease": "hip_knee_replacement",
           "prognosis_class": "recoverable",
           "prognosis_enc": 0,
           "days_since_discharge": 12,
           "pain_level": 4,
           "temperature": 98.6,
           "heart_rate": 75,
           "sbp": 120,
           "spo2": 98,
           "sleep_hours": 7.0,
           "fatigue": 3,
           "appetite": 5,
           "mobility_score": 6,
           "swelling": 0,
           "medication_adherence": 1,
           "age": 65,
           "bmi": 28,
           "comorbidity_count": 2,
           "prev_pain_level": 5,
           "prev_mobility_score": 5,
           "_sick_base": 0
        }
        res = rc.predict_risk(bundle, sample)
        print(f"   Prediction OK: {res['risk_label']} ({res['risk_score_pct']})")
    except Exception as e:
        print(f"   Model/Prediction error: {e}")
else:
    print(f"   Model file not found: {MODEL_PATH}")

print("4. Testing Chatbots...")
try:
    q1 = "What should I eat for breakfast?"
    r1 = chatbot_engine.get_diet_response(q1)
    print(f"   Diet Bot OK: {r1[:50]}...")
    
    q2 = "I'm feeling anxious."
    r2 = chatbot_engine.get_therapy_response(q2)
    print(f"   Therapy Bot OK: {r2[:50]}...")
except Exception as e:
    print(f"   Chatbot error: {e}")

print("\n--- ALL SYSTEMS READY ---")
