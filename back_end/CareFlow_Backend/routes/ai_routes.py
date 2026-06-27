"""
CareFlow Simulator — AI REST API Routes
=======================================
Blueprint: ai_bp  (registered at /api/ai)

Endpoints
---------
POST  /api/ai/evaluate          Single decision evaluation
POST  /api/ai/evaluate/batch    Bulk evaluation (list of decisions)
GET   /api/ai/model/status      Health-check + loaded model info
GET   /api/ai/metrics           Training evaluation metrics
"""

import json
import os
import logging
from flask import Blueprint, request, jsonify

logger = logging.getLogger(__name__)

ai_bp = Blueprint("ai", __name__)

# ---------------------------------------------------------------------------
# Lazy import guard — gives a helpful error if joblib/sklearn are missing
# ---------------------------------------------------------------------------
try:
    from ai_engine.predict import predict_decision, _bundle, _classes
    _AI_READY = True
    _AI_ERROR = None
except Exception as exc:
    _AI_READY = False
    _AI_ERROR = str(exc)
    logger.error("AI engine failed to load: %s", exc)

# ---------------------------------------------------------------------------
# Input validation helpers
# ---------------------------------------------------------------------------
_REQUIRED_FIELDS = ["symptoms", "heart_rate", "blood_pressure",
                    "diagnosis", "student_decision"]

def _validate(payload: dict):
    """Return list of missing required fields."""
    return [f for f in _REQUIRED_FIELDS if f not in payload]


def _coerce_types(payload: dict) -> dict:
    """Convert string numbers to float/int where needed."""
    for key in ("heart_rate", "temperature", "oxygen_saturation"):
        if key in payload:
            try:
                payload[key] = float(payload[key])
            except (ValueError, TypeError):
                pass
    return payload


# ---------------------------------------------------------------------------
# POST /api/ai/evaluate
# ---------------------------------------------------------------------------
@ai_bp.route("/evaluate", methods=["POST"])
def evaluate():
    """
    Evaluate a single student clinical decision.

    Request body (JSON):
    {
        "symptoms": ["chest pain", "shortness of breath"],
        "heart_rate": 120,
        "blood_pressure": "90/60",
        "temperature": 37.2,
        "oxygen_saturation": 91,
        "history": "hypertension",
        "diagnosis": "acute MI",
        "student_decision": "give painkiller only"
    }
    """
    if not _AI_READY:
        return jsonify({"success": False,
                        "message": f"AI engine unavailable: {_AI_ERROR}"}), 503

    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"success": False,
                        "message": "Request body must be valid JSON"}), 400

    missing = _validate(payload)
    if missing:
        return jsonify({"success": False,
                        "message": f"Missing required fields: {missing}"}), 422

    payload = _coerce_types(payload)

    try:
        result = predict_decision(payload)
        return jsonify({"success": True, **result}), 200
    except Exception as exc:
        logger.exception("Prediction error")
        return jsonify({"success": False, "message": str(exc)}), 500


# ---------------------------------------------------------------------------
# POST /api/ai/evaluate/batch
# ---------------------------------------------------------------------------
@ai_bp.route("/evaluate/batch", methods=["POST"])
def evaluate_batch():
    """
    Evaluate a list of student decisions.

    Request body (JSON):  [ {...}, {...}, ... ]
    """
    if not _AI_READY:
        return jsonify({"success": False,
                        "message": f"AI engine unavailable: {_AI_ERROR}"}), 503

    payload = request.get_json(silent=True)
    if not isinstance(payload, list):
        return jsonify({"success": False,
                        "message": "Request body must be a JSON array"}), 400

    if len(payload) > 100:
        return jsonify({"success": False,
                        "message": "Batch limit is 100 decisions per request"}), 413

    results = []
    for i, item in enumerate(payload):
        item = _coerce_types(item)
        missing = _validate(item)
        if missing:
            results.append({"index": i, "success": False,
                             "message": f"Missing fields: {missing}"})
            continue
        try:
            result = predict_decision(item)
            results.append({"index": i, "success": True, **result})
        except Exception as exc:
            results.append({"index": i, "success": False, "message": str(exc)})

    return jsonify({"success": True, "results": results, "count": len(results)}), 200


# ---------------------------------------------------------------------------
# GET /api/ai/model/status
# ---------------------------------------------------------------------------
@ai_bp.route("/model/status", methods=["GET"])
def model_status():
    """Health-check endpoint for the AI model."""
    if not _AI_READY:
        return jsonify({"success": False, "status": "unavailable",
                        "error": _AI_ERROR}), 503

    return jsonify({
        "success":    True,
        "status":     "ready",
        "model_name": _bundle["model_name"],
        "accuracy":   round(_bundle["accuracy"], 4),
        "f1":         round(_bundle["f1"], 4),
        "classes":    _classes,
        "features":   _bundle["feature_shape"],
    }), 200


# ---------------------------------------------------------------------------
# GET /api/ai/metrics
# ---------------------------------------------------------------------------
@ai_bp.route("/metrics", methods=["GET"])
def model_metrics():
    """Return saved training evaluation metrics from metrics.json."""
    metrics_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "ai_engine", "metrics.json"
    )
    try:
        with open(metrics_path) as f:
            metrics = json.load(f)
        return jsonify({"success": True, "metrics": metrics}), 200
    except FileNotFoundError:
        return jsonify({"success": False,
                        "message": "metrics.json not found"}), 404
    except Exception as exc:
        return jsonify({"success": False, "message": str(exc)}), 500
