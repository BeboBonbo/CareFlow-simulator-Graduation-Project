"""
CareFlow Simulator — AI Prediction Engine
==========================================
Loads the trained RandomForestClassifier bundle (model.pkl) once at import
time and exposes a single public function: predict_decision().

Feature engineering here MUST mirror what was done during training:
  - 5 numeric vitals
  - 2 derived features (shock_index, pulse_pressure)
  - 3 label-encoded categoricals (history, diagnosis, student_decision)
  - 20-dim symptom bag-of-words
  Total: 30 features
"""

import os
import re
import logging
import numpy as np
import joblib

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Module-level model load  (happens once when Flask imports this module)
# ---------------------------------------------------------------------------
_MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
_BUNDLE_PATH = os.path.join(_MODEL_DIR, "model.pkl")

_bundle = joblib.load(_BUNDLE_PATH)
_clf = _bundle["model"]
_encoders = _bundle["encoders"]
_classes = _bundle["classes"]          # ['acceptable', 'correct', 'dangerous']

logger.info("CareFlow AI model loaded — %s  (%.1f%% accuracy)",
            _bundle["model_name"], _bundle["accuracy"] * 100)

# ---------------------------------------------------------------------------
# Symptom vocabulary used during training (20 terms → 20 binary flags)
# ---------------------------------------------------------------------------
SYMPTOM_VOCAB = [
    "chest pain", "shortness of breath", "fever", "nausea", "vomiting",
    "headache", "dizziness", "confusion", "fatigue", "weakness",
    "abdominal pain", "cough", "sweating", "palpitations", "swelling",
    "back pain", "rash", "syncope", "numbness", "blurred vision",
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_bp(bp_str: str):
    """Parse '120/80' → (120, 80). Returns (120, 80) on failure."""
    try:
        match = re.match(r"(\d+)\s*/\s*(\d+)", str(bp_str))
        if match:
            return int(match.group(1)), int(match.group(2))
    except Exception:
        pass
    return 120, 80


def _safe_encode(encoder_key: str, value: str):
    """
    Label-encode a categorical value.
    Falls back to 0 if the value was unseen during training,
    preventing ValueErrors at inference time.
    """
    enc = _encoders[encoder_key]
    val = str(value).strip().lower()
    known = [c.lower() for c in enc.classes_]
    if val in known:
        idx = known.index(val)
        return enc.transform([enc.classes_[idx]])[0]
    # Closest match by prefix (graceful degradation)
    for i, c in enumerate(known):
        if c.startswith(val[:4]):
            return enc.transform([enc.classes_[i]])[0]
    return 0


def _symptom_flags(symptoms) -> list:
    """Return 20-dim binary vector for the symptom vocabulary."""
    if isinstance(symptoms, str):
        # Accept pipe-separated or comma-separated strings
        symptoms = re.split(r"[|,]", symptoms)
    text = " ".join(str(s).lower() for s in symptoms)
    return [1 if term in text else 0 for term in SYMPTOM_VOCAB]


def _compute_score(classification: str, confidence: float, vitals: dict) -> int:
    """
    Translate classification + confidence → 0-100 integer score.
    Applies vital-sign derangement penalties.
    """
    base = {"correct": 90, "acceptable": 60, "dangerous": 15}[classification]
    score = base * confidence

    # Penalty for deranged vitals
    hr = vitals.get("heart_rate", 80)
    systolic = vitals.get("systolic", 120)
    spo2 = vitals.get("oxygen_saturation", 98)
    temp = vitals.get("temperature", 37.0)

    if hr > 120 or hr < 50:
        score -= 5
    if systolic < 90 or systolic > 180:
        score -= 5
    if spo2 < 92:
        score -= 5
    if temp > 38.5 or temp < 35.5:
        score -= 3

    return max(0, min(100, round(score)))


_SCORE_BANDS = [
    (85, "Excellent"),
    (70, "Good"),
    (55, "Satisfactory"),
    (40, "Needs Improvement"),
    (0,  "Unsatisfactory"),
]

def _score_band(score: int) -> str:
    for threshold, label in _SCORE_BANDS:
        if score >= threshold:
            return label
    return "Unsatisfactory"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_features(data: dict) -> np.ndarray:
    """
    Convert raw API input dict → 30-feature numpy array.
    Safe against missing keys; uses clinically reasonable defaults.
    """
    # --- Vitals ---
    hr   = float(data.get("heart_rate", 80))
    temp = float(data.get("temperature", 37.0))
    spo2 = float(data.get("oxygen_saturation", 98))
    systolic, diastolic = _parse_bp(data.get("blood_pressure", "120/80"))

    # --- Derived ---
    shock_index    = hr / systolic if systolic > 0 else 1.0
    pulse_pressure = systolic - diastolic

    # --- Categoricals ---
    enc_history  = _safe_encode("history",          data.get("history", "none"))
    enc_diag     = _safe_encode("diagnosis",        data.get("diagnosis", "sepsis"))
    enc_decision = _safe_encode("student_decision", data.get("student_decision", "no intervention needed"))

    # --- Symptom bag-of-words ---
    sym_flags = _symptom_flags(data.get("symptoms", []))

    features = (
        [hr, temp, spo2, float(systolic), float(diastolic),
         shock_index, pulse_pressure,
         enc_history, enc_diag, enc_decision]
        + sym_flags
    )
    return np.array(features, dtype=float).reshape(1, -1)


def predict_decision(data: dict) -> dict:
    """
    Main prediction entry-point.

    Parameters
    ----------
    data : dict
        Raw JSON payload from the frontend / API.

    Returns
    -------
    dict  matching the documented API output schema.
    """
    X = extract_features(data)

    proba_arr  = _clf.predict_proba(X)[0]
    class_idx  = int(np.argmax(proba_arr))
    classification = _classes[class_idx]
    confidence = float(proba_arr[class_idx])

    # Build confidence map
    confidence_map = {cls: round(float(p), 3) for cls, p in zip(_classes, proba_arr)}

    # Vitals dict for score computation
    systolic, diastolic = _parse_bp(data.get("blood_pressure", "120/80"))
    vitals = {
        "heart_rate":        float(data.get("heart_rate", 80)),
        "systolic":          float(systolic),
        "oxygen_saturation": float(data.get("oxygen_saturation", 98)),
        "temperature":       float(data.get("temperature", 37.0)),
    }

    score = _compute_score(classification, confidence, vitals)

    from ai_engine.feedback import generate_feedback
    feedback_data = generate_feedback(classification, data, vitals)

    return {
        "classification": classification,
        "score":          score,
        "score_band":     _score_band(score),
        "feedback":       feedback_data["summary"],
        "details":        feedback_data,
        "confidence":     confidence_map,
        "status":         "success",
    }
