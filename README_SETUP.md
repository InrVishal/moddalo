# Recovery Companion v4 - Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Train the Model (if not already done)

```bash
python run.py
```

This will:
- Generate a dataset of 60,000 patients
- Train the ML model ensemble
- Save the model to `recovery_model_v4.pkl`

### 3. Start the Backend API Server

```bash
python app.py
```

The server will start on `http://localhost:5000`

### 4. Open the Frontend

Open `index.html` in your web browser (Chrome or Edge recommended for audio features).

## Features

### ✅ ML Model Integration
- Uses the actual trained GBM ensemble model from `recovery_companion_v4.py`
- Backend API serves predictions via REST endpoint
- 93.27% accuracy, ROC-AUC 0.9525

### ✅ Multilingual Audio Support
- Supports 14+ languages:
  - English (US/UK)
  - Spanish (Spain/Mexico)
  - French, German, Italian
  - Portuguese (Brazil)
  - Chinese, Japanese, Korean
  - Arabic, Hindi, Russian
- Language selector in audio mode
- Real-time speech-to-text transcription

### ✅ Audio Features
- Web Speech API integration
- Real-time waveform visualization
- Continuous recording support
- Language-specific recognition

## API Endpoints

- `GET /health` - Health check
- `POST /api/predict` - Predict patient risk (requires patient data JSON)

## Notes

- The frontend uses a simple extraction fallback if Claude API is not configured
- For production, configure Claude API key for better NLP extraction
- Audio features require Chrome or Edge browser
- Model must be trained before starting the API server
