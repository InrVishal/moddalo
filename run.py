"""
================================================
  Recovery Companion — VS Code Quick Launcher
================================================
Run this file to:
  1. Check your environment
  2. Train the model (or load existing)
  3. Launch the multimodal HTML UI in browser
  4. Run a sample prediction

Usage:
  python run.py              # train + predict
  python run.py --load       # load saved model, skip training
  python run.py --ui         # open the HTML UI in browser
================================================
"""

import sys
import os
import argparse
import webbrowser

# ── Check dependencies ────────────────────────────────────────────
def check_deps():
    missing = []
    for pkg in ["sklearn", "numpy", "pandas", "matplotlib", "PIL"]:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    if missing:
        print(f"[ERROR] Missing packages: {missing}")
        print(f"        Run: pip install {' '.join(missing)}")
        sys.exit(1)
    print("[OK] All dependencies installed")

# ── Main ─────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Recovery Companion Launcher")
    parser.add_argument("--load", action="store_true", help="Load saved model instead of retraining")
    parser.add_argument("--ui",   action="store_true", help="Open HTML UI in browser")
    parser.add_argument("--predict", action="store_true", help="Run sample predictions only")
    args = parser.parse_args()

    print("\n" + "="*50)
    print("  Recovery Companion — VS Code Launcher")
    print("="*50 + "\n")

    check_deps()

    # Open HTML UI
    if args.ui:
        ui_path = os.path.abspath("recovery_companion_multimodal.html")
        if os.path.exists(ui_path):
            print(f"[WEB] Opening UI: {ui_path}")
            webbrowser.open(f"file://{ui_path}")
        else:
            print("[ERROR] HTML file not found. Make sure recovery_companion_multimodal.html is in this folder.")
        return

    # Import the main module
    try:
        import recovery_companion_v4 as rc
    except ImportError:
        print("[ERROR] recovery_companion_v4.py not found in current directory.")
        print("        Make sure all files are in the same folder.")
        sys.exit(1)

    MODEL_PATH = "recovery_model_v4.pkl"

    if args.load and os.path.exists(MODEL_PATH):
        # Load existing model
        print("[LOAD] Loading saved model...")
        bundle = rc.load_model(MODEL_PATH)
        print(f"[OK] Model loaded from {MODEL_PATH}\n")
    else:
        # Train model
        print("[TRAIN] Training model (this takes ~60 seconds)...")
        bundle, metrics = rc.main()

    if args.predict or args.load:
        # Run a quick sample prediction
        print("\n" + "="*50)
        print("  SAMPLE PREDICTION")
        print("="*50)

        bundle = rc.load_model(MODEL_PATH)

        sample = {
            "disease": "pneumonia", "prognosis_class": "recoverable",
            "prognosis_enc": 0, "days_since_discharge": 8,
            "pain_level": 4, "temperature": 100.1, "heart_rate": 94,
            "sbp": 118, "spo2": 94, "sleep_hours": 5.0, "fatigue": 6,
            "appetite": 5, "mobility_score": 6, "swelling": 0,
            "medication_adherence": 1, "age": 54, "bmi": 26,
            "comorbidity_count": 1, "prev_pain_level": 5,
            "prev_mobility_score": 5, "_sick_base": 0,
        }

        result = rc.predict_risk(bundle, sample)
        print(f"\n  Patient: {sample['disease']} | Age {sample['age']} | Day {sample['days_since_discharge']}")
        print(f"  Risk:    {result['risk_label']} ({result['risk_score_pct']})")
        print(f"  Flags:   {', '.join(result['risk_flags'])}")

    # Open UI
    ui_path = os.path.abspath("recovery_companion_multimodal.html")
    if os.path.exists(ui_path):
        print(f"\n[WEB] Opening multimodal UI in browser...")
        webbrowser.open(f"file://{ui_path}")

    print("\n[OK] Done. Open recovery_companion_multimodal.html for the full Text + Audio UI.")
    print("NOTE: NOT for clinical use.\n")

if __name__ == "__main__":
    main()
