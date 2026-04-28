"""
InterpretationAgent
────────────────────
Takes the list of extracted tests and:
  - Determines whether each value is Normal / Abnormal / Unknown
  - Adds a plain-language meaning explaining what the value means
"""

# ── Reference ranges (adult, general population) ─────────────────────────────
# Format: "test_keyword": (low, high, unit_hint, meaning_low, meaning_high)
REFERENCE_DB = {
    # ── Blood count ─────────────────────────────────────────────────────────
    "hemoglobin": (
        12.0, 17.0, "g/dl",
        "Low haemoglobin (anaemia) – you may feel tired, weak, or short of breath.",
        "High haemoglobin – could indicate dehydration or a blood disorder."
    ),
    "mean corpuscular volume": (
        83.0, 101.0, "fl",
        "Low MCV – red blood cells are smaller than normal; possible iron deficiency anaemia.",
        "High MCV – red blood cells are larger than normal; possible B12 or folate deficiency."
    ),
    "mcv": (
        83.0, 101.0, "fl",
        "Low MCV – red blood cells are smaller than normal; possible iron deficiency anaemia.",
        "High MCV – red blood cells are larger than normal; possible B12 or folate deficiency."
    ),
    "mean corpuscular hemoglobin concentration": (
        31.5, 34.5, "g/dl",
        "Low MCHC – red blood cells have less haemoglobin than normal; may indicate anaemia.",
        "High MCHC – red blood cells are more concentrated than normal."
    ),
    "mchc": (
        31.5, 34.5, "g/dl",
        "Low MCHC – red blood cells have less haemoglobin than normal; may indicate anaemia.",
        "High MCHC – red blood cells are more concentrated than normal."
    ),
    "mean corpuscular hemoglobin": (
        27.0, 33.0, "pg",
        "Low MCH – each red blood cell carries less haemoglobin; possible anaemia.",
        "High MCH – each red blood cell carries more haemoglobin than normal."
    ),
    "mch": (
        27.0, 33.0, "pg",
        "Low MCH – each red blood cell carries less haemoglobin; possible anaemia.",
        "High MCH – each red blood cell carries more haemoglobin than normal."
    ),
    "red cell distribution width": (
        11.5, 14.5, "%",
        "Low RDW – red blood cells are very uniform in size.",
        "High RDW – red blood cells vary a lot in size; may indicate nutritional deficiency."
    ),
    "rdw": (
        11.5, 14.5, "%",
        "Low RDW – red blood cells are very uniform in size.",
        "High RDW – red blood cells vary a lot in size; may indicate nutritional deficiency."
    ),
    "neutrophil lymphocyte ratio": (
        1.0, 3.5, "ratio",
        "Low NLR – generally not clinically significant.",
        "High NLR – may indicate stress, infection, or inflammation."
    ),
    "nlr": (
        1.0, 3.5, "ratio",
        "Low NLR – generally not clinically significant.",
        "High NLR – may indicate stress, infection, or inflammation."
    ),
    "hematocrit": (
        36.0, 50.0, "%",
        "Low haematocrit – suggests anaemia or blood loss.",
        "High haematocrit – may indicate dehydration or polycythaemia."
    ),
    "wbc": (
        4000, 11000, "cells/µl",
        "Low white blood cells – your immune system may be weakened.",
        "High white blood cells – your body may be fighting an infection or inflammation."
    ),
    "rbc": (
        4.2, 5.9, "million/µl",
        "Low red blood cells – possible anaemia.",
        "High red blood cells – may indicate dehydration or lung disease."
    ),
    "platelet": (
        150000, 400000, "cells/µl",
        "Low platelets (thrombocytopenia) – increased risk of bleeding.",
        "High platelets (thrombocytosis) – risk of abnormal clotting."
    ),
    "esr": (
        0, 20, "mm/hr",
        "",
        "High ESR – suggests inflammation, infection, or autoimmune conditions."
    ),
    "crp": (
        0, 5, "mg/l",
        "",
        "High CRP – indicates active inflammation or infection in the body."
    ),

    # ── Glucose / Diabetes ──────────────────────────────────────────────────
    "glucose": (
        70, 100, "mg/dl",
        "Low blood sugar (hypoglycaemia) – can cause dizziness, weakness, or fainting.",
        "High blood sugar (hyperglycaemia) – risk of diabetes if consistently elevated."
    ),
    "hba1c": (
        4.0, 5.7, "%",
        "",
        "High HbA1c – indicates poor blood sugar control; diabetes likely if ≥ 6.5%."
    ),

    # ── Kidney ──────────────────────────────────────────────────────────────
    "creatinine": (
        0.6, 1.2, "mg/dl",
        "Low creatinine – may indicate muscle loss.",
        "High creatinine – suggests kidneys may not be filtering properly."
    ),
    "urea": (
        15, 40, "mg/dl",
        "",
        "High urea – kidneys may be struggling to remove waste from the blood."
    ),
    "bun": (
        7, 20, "mg/dl",
        "",
        "High BUN – possible kidney dysfunction, dehydration, or high-protein diet."
    ),
    "uric acid": (
        3.5, 7.2, "mg/dl",
        "",
        "High uric acid – risk of gout and kidney stones."
    ),

    # ── Liver ───────────────────────────────────────────────────────────────
    "alt": (
        7, 56, "u/l",
        "",
        "High ALT – liver cells may be damaged or inflamed."
    ),
    "ast": (
        10, 40, "u/l",
        "",
        "High AST – possible liver damage, heart issues, or muscle injury."
    ),
    "alp": (
        44, 147, "u/l",
        "",
        "High ALP – could indicate liver or bone disease."
    ),
    "bilirubin": (
        0.1, 1.2, "mg/dl",
        "",
        "High bilirubin – liver may not be processing waste efficiently; can cause jaundice."
    ),
    "albumin": (
        3.5, 5.0, "g/dl",
        "Low albumin – liver disease, malnutrition, or kidney loss of protein.",
        ""
    ),

    # ── Lipids / Cardiac ────────────────────────────────────────────────────
    "cholesterol": (
        0, 200, "mg/dl",
        "",
        "High cholesterol – increases risk of heart disease and stroke."
    ),
    "ldl": (
        0, 100, "mg/dl",
        "",
        "High LDL ('bad' cholesterol) – increases risk of blocked arteries."
    ),
    "hdl": (
        40, 999, "mg/dl",
        "Low HDL ('good' cholesterol) – reduces protection against heart disease.",
        ""
    ),
    "triglyceride": (
        0, 150, "mg/dl",
        "",
        "High triglycerides – linked to heart disease and pancreatitis."
    ),

    # ── Thyroid ─────────────────────────────────────────────────────────────
    "tsh": (
        0.4, 4.0, "miu/l",
        "Low TSH – thyroid may be overactive (hyperthyroidism).",
        "High TSH – thyroid may be underactive (hypothyroidism)."
    ),
    "t3": (
        80, 200, "ng/dl",
        "Low T3 – possible hypothyroidism.",
        "High T3 – possible hyperthyroidism."
    ),
    "t4": (
        5.0, 12.0, "µg/dl",
        "Low T4 – possible hypothyroidism.",
        "High T4 – possible hyperthyroidism."
    ),

    # ── Vitamins / Minerals ─────────────────────────────────────────────────
    "vitamin d": (
        30, 100, "ng/ml",
        "Low Vitamin D – risk of weak bones, fatigue, and low immunity.",
        "Very high Vitamin D – rare; can cause nausea and kidney problems."
    ),
    "vitamin b12": (
        200, 900, "pg/ml",
        "Low Vitamin B12 – can cause anaemia, nerve damage, and fatigue.",
        ""
    ),
    "ferritin": (
        12, 300, "ng/ml",
        "Low ferritin – iron deficiency; can lead to anaemia.",
        "High ferritin – may indicate liver disease, inflammation, or iron overload."
    ),
    "calcium": (
        8.5, 10.5, "mg/dl",
        "Low calcium (hypocalcaemia) – muscle cramps, weak bones.",
        "High calcium (hypercalcaemia) – kidney stones, fatigue, confusion."
    ),
    "sodium": (
        136, 145, "meq/l",
        "Low sodium (hyponatraemia) – can cause confusion, fatigue.",
        "High sodium (hypernatraemia) – dehydration; can cause thirst and confusion."
    ),
    "potassium": (
        3.5, 5.0, "meq/l",
        "Low potassium (hypokalaemia) – muscle weakness, irregular heartbeat.",
        "High potassium (hyperkalaemia) – dangerous heart rhythm problems."
    ),
}


def _keyword_match(test_name: str) -> str | None:
    """Return the best matching key from REFERENCE_DB for a given test name.
    Uses word-subset matching so that 'Hemoglobin' doesn't match
    'mean corpuscular hemoglobin concentration' — all words of the key must
    appear in the test name, and longer (more specific) keys are preferred."""
    name_lower = test_name.lower().strip()

    # Exact match first
    if name_lower in REFERENCE_DB:
        return name_lower

    # Word-subset: all words in the key must be present in the test name
    name_words = set(name_lower.split())
    best_key = None
    best_len = 0
    for key in REFERENCE_DB:
        key_words = set(key.split())
        if key_words.issubset(name_words) and len(key) > best_len:
            best_key = key
            best_len = len(key)
    if best_key:
        return best_key

    # Fallback: simple substring (catches abbreviations like "wbc" in "wbc count")
    for key in REFERENCE_DB:
        if key in name_lower or name_lower in key:
            return key
    return None


class InterpretationAgent:
    def interpret(self, extracted: dict) -> list:
        """
        Takes the dict from ExtractionAgent and returns a list of dicts:
        [
          {
            "test": "Hemoglobin",
            "value": "9.2",
            "unit": "g/dL",
            "range": "12–17",
            "status": "Abnormal",
            "meaning": "Low haemoglobin (anaemia) – you may feel tired..."
          },
          ...
        ]
        """
        results = []
        for item in extracted.get("tests", []):
            test  = item.get("test", "")
            value = item.get("value", "")
            unit  = item.get("unit", "")
            rng   = item.get("range", "")

            # ── Qualitative results (Positive/Negative/Detected etc.) ────────
            if item.get("qualitative"):
                val_lower = value.lower()
                # Check negatives first (they contain "not", "non", "absent")
                if any(w in val_lower for w in ("not detected", "non-reactive", "non reactive",
                                                 "nonreactive", "not reactive", "negative",
                                                 "absent", "nil")):
                    status  = "Negative"
                    meaning = f"{test} result is negative — this is generally a healthy result."
                elif any(w in val_lower for w in ("positive", "detected", "reactive", "present")):
                    status  = "Positive"
                    meaning = f"{test} result is positive — please consult your doctor for advice."
                else:
                    status  = "Unknown"
                    meaning = ""
                results.append({
                    "test": test, "value": value, "unit": unit,
                    "range": rng, "status": status, "meaning": meaning,
                })
                continue

            try:
                numeric = float(value.replace(",", ""))
            except (ValueError, TypeError):
                results.append({
                    "test": test, "value": value, "unit": unit,
                    "range": rng, "status": "Unknown", "meaning": ""
                })
                continue

            key = _keyword_match(test)
            if key:
                low, high, _, meaning_low, meaning_high = REFERENCE_DB[key]
                if numeric < low:
                    status  = "Abnormal"
                    meaning = meaning_low or f"{test} is below the normal range."
                    if not rng:
                        rng = f"{low}–{high}"
                elif numeric > high:
                    status  = "Abnormal"
                    meaning = meaning_high or f"{test} is above the normal range."
                    if not rng:
                        rng = f"{low}–{high}"
                else:
                    status  = "Normal"
                    meaning = f"{test} is within the healthy range."
                    if not rng:
                        rng = f"{low}–{high}"
            else:
                # Unknown reference range
                if rng:
                    # Try to parse from extracted range string e.g. "12-17" or "12–17"
                    import re
                    m = re.search(r"([\d.]+)\s*[-–]\s*([\d.]+)", rng)
                    if m:
                        try:
                            lo, hi = float(m.group(1)), float(m.group(2))
                            if numeric < lo:
                                status, meaning = "Abnormal", f"{test} is below the provided reference range."
                            elif numeric > hi:
                                status, meaning = "Abnormal", f"{test} is above the provided reference range."
                            else:
                                status, meaning = "Normal", f"{test} is within the provided reference range."
                        except ValueError:
                            status, meaning = "Unknown", "Reference range not recognised."
                    else:
                        status, meaning = "Unknown", "No reference range available for this test."
                else:
                    status, meaning = "Unknown", "No reference range available for this test."

            results.append({
                "test":    test,
                "value":   f"{value} {unit}".strip(),
                "unit":    unit,
                "range":   rng,
                "status":  status,
                "meaning": meaning,
            })

        return results