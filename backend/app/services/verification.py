"""Certificate verification orchestration.

Thin layer between the API and the AI engine. AI dependencies
(OCR/ML stack) are optional: when they are missing the service reports
itself unavailable instead of crashing the app.
"""
import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)

try:
    from app.ai_engine.verify_certificate import CertificateVerifier
    from app.ai_engine.explain_results import ExplanationGenerator

    _verifier = CertificateVerifier()
    _explainer = ExplanationGenerator()
    AI_AVAILABLE = True
    AI_UNAVAILABLE_REASON = ""
except Exception as exc:  # ImportError at import-time or missing binaries at init-time
    AI_AVAILABLE = False
    AI_UNAVAILABLE_REASON = str(exc)
    _verifier = None  # type: ignore[assignment]
    _explainer = None  # type: ignore[assignment]

INSTALL_HINT = (
    "AI verification is not available on this server. Install the optional "
    "AI/OCR stack with: pip install -r requirements-ai.txt "
    "(plus Tesseract OCR and Poppler), then restart the backend."
)


def run_verification(file_path: str) -> dict:
    """Run OCR + classification + heuristics and return a result dict with an explanation."""
    if not AI_AVAILABLE or _verifier is None or _explainer is None:
        raise RuntimeError(INSTALL_HINT)

    verification_result = _verifier.verify(file_path)
    verification_result["explanation"] = _explainer.generate_explanation(verification_result)
    # Keep extracted_data JSON-serializable for DB storage (Text column)
    if isinstance(verification_result.get("extracted_data"), dict):
        verification_result["extracted_data"] = json.dumps(verification_result["extracted_data"])
    logger.info("Verification completed for %s -> %s", file_path, verification_result["result"])
    return verification_result


def status() -> dict:
    """Expose AI availability for the health endpoint."""
    return {
        "ai_available": AI_AVAILABLE,
        "reason": AI_UNAVAILABLE_REASON or None,
    }
