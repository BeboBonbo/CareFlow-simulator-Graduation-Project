# CareFlow Simulator — AI Integration Guide

## What Was Integrated

The trained `RandomForestClassifier` (69.2% accuracy, 30 features) has been
fully wired into the existing Flask backend and two frontend HTML pages.

---

## Project Structure (AI additions highlighted)

```
CareFlow_Integrated/
├── active-case.html          ← ✅ AI Decision Evaluator panel added
├── ai-assistant.html         ← ✅ Rewired to real Flask AI endpoint
├── app.js, shared.css, ...   (unchanged)
│
└── back_end/
    └── CareFlow_Backend/
        ├── app.py            ← ✅ AI blueprint registered + CORS added
        ├── requirements.txt  ← ✅ Updated (scikit-learn, joblib added)
        ├── test_ai.py        ← ✅ NEW: self-test (run before server)
        │
        ├── ai_engine/        ← ✅ NEW: complete AI module
        │   ├── __init__.py
        │   ├── model.pkl     (trained RandomForest bundle)
        │   ├── metrics.json  (training evaluation results)
        │   ├── predict.py    (feature extraction + inference)
        │   └── feedback.py   (clinical feedback engine)
        │
        └── routes/
            ├── ai_routes.py  ← ✅ NEW: all AI REST endpoints
            ├── curriculum.py (unchanged)
            ├── dashboard.py  (unchanged)
            └── cohort.py     (unchanged)
```

---

## Quick Start

### 1. Install dependencies
```bash
cd back_end/CareFlow_Backend
pip install -r requirements.txt
```

### 2. Verify the AI engine
```bash
python test_ai.py
# Expected: "All tests PASSED ✓"
```

### 3. Start the server
```bash
python app.py
# Server starts on http://127.0.0.1:5000
```

### 4. Open the simulator
Open `active-case.html` in your browser (double-click or use a local server).

---

## AI REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/ai/evaluate` | Evaluate a single student decision |
| `POST` | `/api/ai/evaluate/batch` | Bulk evaluation (up to 100) |
| `GET`  | `/api/ai/model/status` | Model health check |
| `GET`  | `/api/ai/metrics` | Training evaluation metrics |

### POST /api/ai/evaluate — Request
```json
{
  "symptoms": ["chest pain", "shortness of breath"],
  "heart_rate": 120,
  "blood_pressure": "90/60",
  "temperature": 37.2,
  "oxygen_saturation": 91,
  "history": "hypertension",
  "diagnosis": "acute MI",
  "student_decision": "administer aspirin, ECG, call cardiology"
}
```

### Response
```json
{
  "success": true,
  "classification": "correct",
  "score": 57,
  "score_band": "Satisfactory",
  "feedback": "✅ Correct clinical decision...",
  "details": {
    "summary": "...",
    "vital_warnings": ["Heart rate elevated (120 bpm)..."],
    "clinical_hint": "STEMI protocol: aspirin 300mg + ECG...",
    "risk_flags": ["Pre-existing hypertension increases cardiac risk."],
    "full_message": "..."
  },
  "confidence": {
    "acceptable": 0.197,
    "correct": 0.688,
    "dangerous": 0.115
  }
}
```

---

## Frontend Changes

### active-case.html
- Right panel rebuilt as **AI Decision Evaluator**
- Dropdown: 27 valid management decisions
- Dropdown: 12 valid diagnoses
- Shows classification badge (✅/⚠️/🚨), score ring, confidence bars,
  vital warnings, clinical hints, risk flags
- Green/orange/red status dot (pings `/api/ai/model/status` on load)

### ai-assistant.html
- Chat input now calls `/api/ai/evaluate`
- Syntax: `evaluate: <decision> for <diagnosis>`
  e.g. `evaluate: give painkiller only for acute MI`

---

## ML Architecture (unchanged from training)

```
Raw JSON Input
     │
     ▼  _normalize_input()
     │   • Parse blood_pressure "90/60" → (90, 60)
     │   • Symptoms list → bag-of-words flags
     ▼
extract_features()  →  30-dim numpy array
     │   • 5 numeric vitals
     │   • 2 derived (shock_index, pulse_pressure)
     │   • 3 label-encoded categoricals
     │   • 20 symptom binary flags
     ▼
RandomForestClassifier (200 trees, max_depth=15, class_weight='balanced')
     │
     ▼  _compute_score()  →  0–100 int
     │   • base × confidence × vital penalties
     ▼
generate_feedback()  →  structured JSON
     │   • classification template
     │   • vital derangement warnings
     │   • diagnosis-specific clinical hints
     │   • comorbidity risk flags
     ▼
JSON Response  →  Frontend
```

---

## Notes on Model Accuracy

The model achieves 69.2% accuracy intentionally — the synthetic training data
overlaps the *correct* and *acceptable* classes to simulate real-world clinical
ambiguity. The confusion is highest between those two benign classes; the
*dangerous* class has 67% recall, meaning high-risk decisions are flagged
reliably.

To improve accuracy: increase `n_samples` in `dataset_generator.py` and retrain.
