# Recovery Companion — VS Code Setup Guide

## 📁 Project Structure
```
recovery-companion/
├── recovery_companion_v4.py          ← ML training pipeline (20 diseases)
├── recovery_companion_multimodal.html ← Text + Audio UI
├── recovery_model_v4.pkl             ← Trained model (71 MB)
├── run.py                            ← Quick launcher
├── requirements.txt                  ← Dependencies
└── README.md                         ← This file
```

## ⚡ Quick Start (VS Code Terminal)

```bash
# Step 1: Install dependencies
pip install -r requirements.txt

# Step 2: Train the model + open UI
python run.py

# OR: Load existing model (skip training)
python run.py --load

# OR: Just open the HTML UI
python run.py --ui
```

## 🧠 Model Details
- **Dataset**: 55,800 synthetic patients across 20 disease categories
- **Algorithm**: Calibrated GBM + Extra Trees + Logistic Regression (Soft Vote)
- **Accuracy**: 93.27% | **ROC-AUC**: 0.9525
- **Input modes**: Tabular, Text (NLP), Audio (Web Speech API)

## 🏥 Disease Categories (20 total)
| System | Diseases |
|--------|---------|
| Cardiovascular | Acute MI, Heart Failure |
| Oncology | Solid Tumor, Metastatic Cancer, Hematologic |
| Neurological | Stroke |
| Orthopedic | Hip/Knee Replacement, Spinal Surgery |
| Respiratory | Pneumonia, COPD, Pulmonary Embolism |
| Endocrine | Diabetic Ketoacidosis |
| Renal | Chronic Kidney Disease |
| GI/Hepatic | GI Surgery, Liver Cirrhosis |
| Infectious | Sepsis, Post-COVID |
| Mental Health | Psychiatric Crisis |
| Geriatric | Frailty Syndrome |
| Trauma | Traumatic Injury |

## 🎙 Using the Multimodal UI
1. Open `recovery_companion_multimodal.html` in **Chrome or Edge**
2. Choose **Text** or **Audio** input mode
3. Type or speak a patient description in plain English
4. Click **Analyze** — Claude NLP extracts vitals, model predicts risk

## ⚕ Disclaimer
This is a **research/hackathon prototype only**.
NOT intended for clinical use or medical diagnosis.
Always consult a licensed healthcare professional.
