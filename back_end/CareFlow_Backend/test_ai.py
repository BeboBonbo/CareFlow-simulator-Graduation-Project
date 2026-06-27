#!/usr/bin/env python3
"""
CareFlow Simulator — AI Integration Self-Test
=============================================
Run this BEFORE starting the server to verify the AI engine loads correctly.

Usage:
    cd back_end/CareFlow_Backend
    python test_ai.py
"""

import sys
import os

# Add the backend root to sys.path so ai_engine can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("CareFlow AI Integration Self-Test")
print("=" * 60)

# ── 1. Model load ─────────────────────────────────────────────────────────────
print("\n[1/4] Loading AI model bundle...")
try:
    from ai_engine.predict import predict_decision, _bundle, _classes
    print(f"  ✓ {_bundle['model_name']} loaded")
    print(f"  ✓ Accuracy: {_bundle['accuracy']:.1%}  |  Classes: {_classes}")
except Exception as e:
    print(f"  ✗ FAILED: {e}")
    sys.exit(1)

# ── 2. Feature extraction ─────────────────────────────────────────────────────
print("\n[2/4] Testing feature extraction...")
try:
    from ai_engine.predict import extract_features
    import numpy as np
    sample = {
        "symptoms": ["chest pain", "shortness of breath"],
        "heart_rate": 120, "blood_pressure": "90/60",
        "temperature": 37.2, "oxygen_saturation": 91,
        "history": "hypertension", "diagnosis": "acute MI",
        "student_decision": "administer aspirin, ECG, call cardiology",
    }
    X = extract_features(sample)
    assert X.shape == (1, 30), f"Expected (1,30), got {X.shape}"
    print(f"  ✓ Feature vector shape: {X.shape}  — 30 features ✓")
except Exception as e:
    print(f"  ✗ FAILED: {e}")
    sys.exit(1)

# ── 3. Prediction (correct decision) ─────────────────────────────────────────
print("\n[3/4] Predicting CORRECT decision...")
try:
    result = predict_decision(sample)
    print(f"  ✓ Classification : {result['classification']}")
    print(f"  ✓ Score          : {result['score']}/100 ({result['score_band']})")
    print(f"  ✓ Confidence     : { {k: f'{v:.0%}' for k,v in result['confidence'].items()} }")
except Exception as e:
    print(f"  ✗ FAILED: {e}")
    sys.exit(1)

# ── 4. Prediction (dangerous decision) ───────────────────────────────────────
print("\n[4/4] Predicting DANGEROUS decision...")
try:
    bad = dict(sample, student_decision="give painkiller only")
    r2  = predict_decision(bad)
    print(f"  ✓ Classification : {r2['classification']}")
    print(f"  ✓ Vital warnings : {len(r2['details']['vital_warnings'])} flagged")
except Exception as e:
    print(f"  ✗ FAILED: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("All tests PASSED  ✓")
print("=" * 60)
print("\nStart the server with:")
print("  cd back_end/CareFlow_Backend")
print("  python app.py")
print("\nThen open active-case.html in your browser.")
print()
