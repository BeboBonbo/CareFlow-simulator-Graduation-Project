"""
CareFlow Simulator — Clinical Feedback Engine
==============================================
Generates profession-level, evidence-based textual feedback for each
student decision, layering three sources:
  1. Classification templates (correct / acceptable / dangerous)
  2. Vital-sign derangement warnings
  3. Diagnosis-specific clinical reminders
"""

# ---------------------------------------------------------------------------
# Classification templates
# ---------------------------------------------------------------------------
_TEMPLATES = {
    "correct": (
        "✅ Correct clinical decision. Your management aligns with "
        "evidence-based guidelines for this presentation. "
        "Continue to monitor the patient closely."
    ),
    "acceptable": (
        "⚠️ Acceptable decision, but not optimal. Your approach avoids "
        "immediate harm, yet a more targeted intervention would improve "
        "patient outcomes. Review the recommended protocol below."
    ),
    "dangerous": (
        "🚨 Dangerous decision detected. Immediate reassessment required. "
        "Your chosen action poses significant risk of patient harm. "
        "Review vital signs and apply the correct clinical pathway immediately."
    ),
}

# ---------------------------------------------------------------------------
# Vital-sign thresholds → warning messages
# ---------------------------------------------------------------------------
def _vital_warnings(vitals: dict) -> list:
    warnings = []
    hr  = vitals.get("heart_rate", 80)
    sys = vitals.get("systolic", 120)
    spo2= vitals.get("oxygen_saturation", 98)
    temp= vitals.get("temperature", 37.0)

    if hr > 120:
        warnings.append(f"Heart rate elevated ({hr:.0f} bpm) — evaluate for cardiac or hypovolemic cause.")
    elif hr < 50:
        warnings.append(f"Heart rate critically low ({hr:.0f} bpm) — consider bradycardia protocol.")

    if sys < 90:
        warnings.append(f"Blood pressure critically low ({sys:.0f} mmHg) — IV fluid resuscitation mandatory.")
    elif sys > 180:
        warnings.append(f"Hypertensive emergency ({sys:.0f} mmHg) — initiate antihypertensive therapy.")

    if spo2 < 92:
        warnings.append(f"Oxygen saturation at {spo2:.0f}% — administer supplemental oxygen immediately.")

    if temp > 38.5:
        warnings.append(f"Fever ({temp:.1f}°C) — consider infectious etiology; obtain blood cultures.")
    elif temp < 35.5:
        warnings.append(f"Hypothermia ({temp:.1f}°C) — active warming and close monitoring required.")

    return warnings


# ---------------------------------------------------------------------------
# Diagnosis-specific clinical hints
# ---------------------------------------------------------------------------
_CLINICAL_HINTS = {
    "acute mi":
        "STEMI protocol: aspirin 300 mg + ECG within 10 min + cath lab activation within 90 min (door-to-balloon).",
    "heart failure exacerbation":
        "IV diuretics (furosemide), oxygen therapy, fluid restriction, daily weights, BNP monitoring.",
    "pneumonia":
        "CURB-65 scoring to guide admission. Start antibiotics within 4 h. Blood cultures before antibiotics.",
    "sepsis":
        "Sepsis-3 bundle: blood cultures → broad-spectrum antibiotics within 1 h → IV fluids 30 mL/kg → lactate.",
    "stroke":
        "CT head (rule out haemorrhage) → tPA within 4.5 h of onset if eligible → neurology consult.",
    "anaphylaxis":
        "Epinephrine 0.3–0.5 mg IM (anterolateral thigh) immediately. Airway, oxygen, IV fluids, steroids.",
    "diabetic ketoacidosis":
        "IV insulin infusion, aggressive IV fluid replacement, potassium monitoring, hourly glucose checks.",
    "pulmonary embolism":
        "PERC/Wells score → CT pulmonary angiography → anticoagulation (heparin / LMWH) promptly.",
    "hypertensive crisis":
        "IV labetalol or nicardipine; target: reduce MAP by ≤25% in first hour. Avoid rapid overcorrection.",
    "appendicitis":
        "NPO, IV fluids, surgical consult within 6 h. Avoid opioids before diagnosis confirmation if possible.",
    "meningitis":
        "LP → IV ceftriaxone + dexamethasone within 1 h. Do not delay antibiotics for imaging if LP delayed.",
    "gastroenteritis":
        "Oral or IV rehydration, antiemetics, electrolyte monitoring. Antibiotics only if bacterial cause confirmed.",
}

# ---------------------------------------------------------------------------
# History risk flags
# ---------------------------------------------------------------------------
_HISTORY_FLAGS = {
    "hypertension":    "Pre-existing hypertension increases cardiac and stroke risk.",
    "diabetes":        "Monitor blood glucose closely; hyperglycaemia worsens outcomes in acute illness.",
    "heart failure":   "Fluid management is critical; avoid aggressive IV fluids.",
    "copd":            "Oxygen target SpO₂ 88–92%; high-flow O₂ may suppress respiratory drive.",
    "asthma":          "Avoid NSAIDs and beta-blockers. Early bronchodilators and steroids.",
    "coronary artery disease": "Antiplatelet therapy must be continued; statin therapy review.",
    "chronic kidney disease": "Adjust drug doses for eGFR. Avoid nephrotoxic agents.",
    "atrial fibrillation": "Anticoagulation status critical — check INR/DOAC compliance.",
}

# ---------------------------------------------------------------------------
# Public function
# ---------------------------------------------------------------------------

def generate_feedback(classification: str, data: dict, vitals: dict) -> dict:
    """
    Build a structured feedback dictionary.

    Returns
    -------
    dict with keys: summary, vital_warnings, clinical_hint, risk_flags, full_message
    """
    summary = _TEMPLATES.get(classification, "Assessment complete.")

    vw = _vital_warnings(vitals)

    diag = str(data.get("diagnosis", "")).lower().strip()
    hint = _CLINICAL_HINTS.get(diag, "Follow current clinical guidelines for this diagnosis.")

    hist = str(data.get("history", "")).lower().strip()
    flags = []
    for key, msg in _HISTORY_FLAGS.items():
        if key in hist:
            flags.append(msg)

    # Full narrative message
    parts = [summary]
    if vw:
        parts.append("Vital sign concerns:\n" + "\n".join(f"  • {w}" for w in vw))
    parts.append(f"Clinical reminder: {hint}")
    if flags:
        parts.append("Risk factors:\n" + "\n".join(f"  • {f}" for f in flags))

    return {
        "summary":       summary,
        "vital_warnings": vw,
        "clinical_hint":  hint,
        "risk_flags":     flags,
        "full_message":   "\n\n".join(parts),
    }
