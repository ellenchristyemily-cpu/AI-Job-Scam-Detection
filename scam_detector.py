
import re

SCAM_KEYWORDS = {
    "registration fee": "Asking for registration fee",
    "security deposit": "Asking for security deposit",
    "pay money": "Requesting money",
    "advance payment": "Asking for advance payment",
    "no interview": "Job offered without interview",
    "work from home": "Work-from-home claim (verify employer)",
    "guaranteed job": "Guaranteed job promise",
    "limited vacancies": "Urgency pressure",
    "whatsapp": "WhatsApp-based contact",
    "processing fee": "Asking for processing fee"
}


def detect_scam(text):
    text_lower = text.lower()

    detected_reasons = []

    for keyword, reason in SCAM_KEYWORDS.items():
        if keyword in text_lower:
            detected_reasons.append(reason)

    # Simple rule-based risk score
    score = min(len(detected_reasons) * 20, 100)

    if score >= 60:
        risk = "High Risk"
    elif score >= 20:
        risk = "Medium Risk"
    else:
        risk = "Low Risk"

    return score, risk, detected_reasons
