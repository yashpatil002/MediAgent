"""
ExtractionAgent
───────────────
Parses raw medical report text and extracts structured data.
Handles real lab report formats from labs like In Vitro, Thyrocare, SRL, Sorus, etc.
"""

import re

# ── Known medical test names (whitelist) ──────────────────────────────────────
KNOWN_TESTS = [
    "hemoglobin", "haemoglobin", "hb",
    "rbc count", "rbc", "red blood cell",
    "hematocrit", "haematocrit", "pcv",
    "mean corpuscular volume", "mcv",
    "mean corpuscular hemoglobin concentration", "mchc",
    "mean corpuscular hemoglobin", "mch",
    "red cell distribution width", "rdw",
    "white blood cell count", "wbc count", "wbc", "total wbc",
    "neutrophils", "neutrophil",
    "lymphocytes", "lymphocyte",
    "monocytes", "monocyte",
    "eosinophils", "eosinophil",
    "basophils", "basophil",
    "platelet count", "platelets",
    "neutrophil lymphocyte ratio", "nlr",
    "esr", "erythrocyte sedimentation",
    "crp", "c-reactive protein",
    "blood glucose", "glucose", "fasting glucose", "fbs", "rbs", "ppbs",
    "hba1c", "glycated hemoglobin",
    "creatinine", "serum creatinine",
    "urea", "blood urea",
    "bun", "blood urea nitrogen",
    "uric acid", "serum uric acid",
    "sodium", "serum sodium",
    "potassium", "serum potassium",
    "calcium", "serum calcium",
    "chloride",
    "total bilirubin", "bilirubin",
    "direct bilirubin",
    "indirect bilirubin",
    "sgpt", "alt", "alanine aminotransferase",
    "sgot", "ast", "aspartate aminotransferase",
    "alp", "alkaline phosphatase",
    "total protein",
    "albumin", "serum albumin",
    "globulin",
    "tsh", "thyroid stimulating hormone",
    "t3", "triiodothyronine",
    "t4", "thyroxine",
    "total cholesterol", "cholesterol",
    "ldl", "ldl cholesterol",
    "hdl", "hdl cholesterol",
    "triglycerides", "triglyceride",
    "vldl",
    "vitamin d", "25-oh vitamin d",
    "vitamin b12", "cobalamin",
    "ferritin", "serum ferritin",
    "serum iron", "iron",
    "tibc",
    "troponin",
    "insulin",
    "prolactin",
    "testosterone",
    "psa",
    # Qualitative tests
    "rdrp gene", "e gene", "rnase", "sars-cov-2", "sars cov", "covid",
    "hbsag", "hiv", "hcv", "dengue", "malaria", "malarial parasite",
    "typhoid", "widal", "vdrl", "tpha", "rpr",
    "urine", "uric",
]

# Words that must NEVER be treated as test names
BLACKLIST = {
    "reg", "reg.", "reg no", "registration", "date", "name", "age", "sex",
    "gender", "location", "ref", "ref by", "referred", "report", "page",
    "approved", "generated", "collected", "dispatch", "specimen", "method",
    "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct",
    "nov", "dec", "tele", "no", "by", "on", "at", "of", "to", "in",
    "end", "test", "parameter", "result", "unit", "reference", "interval",
    "calculated", "microscopy", "laser", "electrical", "impedance", "flow",
    "cytometry", "complete", "blood", "count", "differential", "peripheral",
    "smear", "examination", "morphology", "malarial", "parasite", "detected",
    "normochromic", "normocytic", "adequate", "normal", "limits", "within",
    "electronically", "authenticated", "done", "sample", "pathology",
}


def _is_valid_test_name(name: str) -> bool:
    name_lower = name.lower().strip()
    if len(name_lower) < 2 or len(name_lower) > 80:
        return False
    if re.match(r"^[\d\s\-\.\/:]+$", name_lower):
        return False
    if name_lower[0].isdigit():
        return False
    first_word = name_lower.split()[0].rstrip(".")
    if first_word in BLACKLIST or name_lower in BLACKLIST:
        return False
    return True


def _fuzzy_known(name: str) -> bool:
    nl = name.lower()
    for k in KNOWN_TESTS:
        if k in nl or nl in k:
            return True
    return False


# ── Compiled patterns ─────────────────────────────────────────────────────────

# Pattern A: single-space separated columns (In Vitro, Thyrocare style)
# e.g. "Hemoglobin 13.1 g/dL 13.0 - 17.0"
# e.g. "White Blood Cell Count 3400 /cmm 4000 - 10000"
_PAT_SINGLESPACE = re.compile(
    r"^(?P<test>[A-Za-z][A-Za-z0-9 /\(\)\-\.]{1,70}?)\s+"
    r"(?P<value>[\d,]+(?:\.\d+)?)\s*"
    r"(?P<unit>[a-zA-Z/%µμ][a-zA-Z0-9/%µμ\.³\-/]*)?\s*"
    r"(?P<range>[\d,\.]+\s*[-–]\s*[\d,\.]+)?$"
)

# Pattern B: colon-separated
# e.g. "Hemoglobin : 13.1 g/dL  (Normal: 13.0-17.0)"
# e.g. "Hemoglobin: 9.2 g/dL (Normal: 12-17)"   ← pasted text (no space before colon)
# \s* makes the space before ':' optional so both lab-PDF and paste formats are caught.
_PAT_COLON = re.compile(
    r"^(?P<test>[A-Za-z][A-Za-z0-9 /\(\)\.]{0,70}?)\s*[:\-]\s*"
    r"(?P<value>[\d,]+(?:\.\d+)?)\s*"
    r"(?P<unit>[a-zA-Z/%µμ][a-zA-Z0-9/%µμ\.³\-/]*)?"
)

# Pattern C: qualitative with optional asterisks (Sorus/COVID style)
# e.g. "RdRp gene * NEGATIVE"  "SARS-COV-2 RNA * NEGATIVE"  "HIV : Non-Reactive"
_PAT_QUALITATIVE = re.compile(
    r"^(?P<test>[A-Za-z][A-Za-z0-9 /\(\)\-\.]{1,70}?)"
    r"(?:\s*\*+\s*|\s*[:\-]\s*|\s+)"
    r"(?P<qual>(?:not\s+detected|not\s+reactive|non[-\s]?reactive|detected|"
    r"positive|negative|reactive|present|absent|nil|trace|pass))\s*$",
    re.IGNORECASE
)

# Pattern D: orphan value line (value appears on next line after a multi-word test name)
# e.g. "Neutrophil : Lymphocyte Ratio\n( NLR )\n( Method : Calculated )\n2.52 Ratio 1.1 - 3.5"
_PAT_ORPHAN_VALUE = re.compile(
    r"^(?P<value>[\d,]+(?:\.\d+)?)\s*"
    r"(?P<unit>[a-zA-Z/%µμ][a-zA-Z0-9/%µμ\.³\-/]*)?\s*"
    r"(?P<range>[\d,\.]+\s*[-–]\s*[\d,\.]+)?$"
)

# Lines that are purely parenthetical / method notes — skip them
_PAT_SKIP = re.compile(
    r"^\s*\(.*\)\s*$|"                          # pure parenthetical like "( Calculated )"
    r"^\s*by\s+|^\s*method\s*:|"
    r"^(approved|generated|collected|dispatch|page\s+\d|end\s+of)",
    re.IGNORECASE
)


class ExtractionAgent:
    def extract(self, text: str) -> dict:
        return {
            "tests": self._extract_tests(text),
            "patient_info": self._extract_patient_info(text),
            "report_date": self._extract_date(text),
        }

    def _extract_tests(self, text: str) -> list:
        found = {}
        lines = text.splitlines()
        pending_test = None   # For multi-line: store test name waiting for a value

        for i, raw_line in enumerate(lines):
            line = raw_line.strip()
            if not line or len(line) < 3:
                pending_test = None
                continue

            # Skip pure parenthetical / method / footer lines
            if _PAT_SKIP.match(line):
                continue

            # ── Pattern C: qualitative (try first — catches COVID asterisk lines) ──
            m = _PAT_QUALITATIVE.match(line)
            if m:
                test_name = m.group("test").strip().rstrip("*").strip()
                result    = m.group("qual").strip()
                if len(test_name) >= 2 and not test_name[0].isdigit():
                    key = test_name.lower()
                    if key not in found:
                        found[key] = {
                            "test":        test_name,
                            "value":       result,
                            "unit":        "",
                            "range":       "",
                            "qualitative": True,
                        }
                pending_test = None
                continue

            # ── Pattern D: orphan value (value-only line, attach to pending test) ──
            m = _PAT_ORPHAN_VALUE.match(line)
            if m and pending_test:
                key = pending_test.lower()
                if key not in found:
                    rng = (m.group("range") or "").strip()
                    found[key] = {
                        "test":  pending_test,
                        "value": m.group("value").replace(",", ""),
                        "unit":  (m.group("unit") or "").strip(),
                        "range": rng,
                    }
                pending_test = None
                continue

            # ── Pattern A: single-space separated columns ──────────────────────
            m = _PAT_SINGLESPACE.match(line)
            if m:
                test_name = m.group("test").strip()
                if _is_valid_test_name(test_name) and _fuzzy_known(test_name):
                    key = test_name.lower()
                    if key not in found:
                        rng = (m.group("range") or "").strip()
                        found[key] = {
                            "test":  test_name,
                            "value": m.group("value").replace(",", ""),
                            "unit":  (m.group("unit") or "").strip(),
                            "range": rng,
                        }
                    pending_test = None
                    continue

            # ── Pattern B: colon-separated ─────────────────────────────────────
            m = _PAT_COLON.match(line)
            if m:
                test_name = m.group("test").strip()
                if _is_valid_test_name(test_name) and _fuzzy_known(test_name):
                    key = test_name.lower()
                    if key not in found:
                        rng_m = re.search(r"([\d\.]+)\s*[-–]\s*([\d\.]+)", line[m.end():])
                        found[key] = {
                            "test":  test_name,
                            "value": m.group("value").replace(",", ""),
                            "unit":  (m.group("unit") or "").strip(),
                            "range": rng_m.group(0).strip() if rng_m else "",
                        }
                    pending_test = None
                    continue

            # ── Set pending test if this line looks like a test name without a value ──
            # e.g. "Neutrophil : Lymphocyte Ratio" — value on next line
            name_only = re.match(
                r"^(?P<test>[A-Za-z][A-Za-z0-9 /\(\)\-\.]{2,70}?)\s*$", line
            )
            if name_only:
                candidate = name_only.group("test").strip()
                if _is_valid_test_name(candidate) and _fuzzy_known(candidate):
                    pending_test = candidate
                else:
                    pending_test = None
            else:
                pending_test = None

        return list(found.values())

    def _extract_patient_info(self, text: str) -> dict:
        info = {}
        name_m = re.search(r"Name\s*[:\-]\s*([A-Z][A-Za-z\s\.]+?)(?:\n|Age|Sex|$)", text)
        if name_m:
            info["name"] = name_m.group(1).strip()
        age_m = re.search(r"Age[/\s]Sex\s*[:\-]?\s*(\d+)\s*Years?\s*/\s*(\w+)", text, re.I)
        if age_m:
            info["age"]  = age_m.group(1)
            info["sex"]  = age_m.group(2)
        else:
            age_m2 = re.search(r"Age\s*[:\-]\s*(\d+)", text, re.I)
            if age_m2:
                info["age"] = age_m2.group(1)
        return info

    def _extract_date(self, text: str) -> str:
        m = re.search(
            r"\b(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4}|\d{4}[\/\-\.]\d{1,2}[\/\-\.]\d{1,2}"
            r"|\d{1,2}-[A-Za-z]{3}-\d{4})\b",
            text
        )
        return m.group(1) if m else ""