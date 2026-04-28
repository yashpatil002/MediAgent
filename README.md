# 🏥 MediAgent – Medical Report Simplifier

MediAgent is a Streamlit-based web application that helps users understand their medical lab reports. Upload a report (or paste the text), and the app will extract test results, explain medical jargon in plain language, flag abnormal values, and suggest actionable health precautions.

> ⚠️ **Disclaimer:** MediAgent is for informational purposes only. Always consult a qualified doctor for diagnosis and treatment.

---

## Features

- **Multi-format document ingestion** — accepts PDF, PNG, JPG/JPEG, and plain-text files, plus direct text paste
- **Structured data extraction** — parses test names, numeric values, units, and reference ranges from real-world lab report layouts (In Vitro, Thyrocare, SRL, Sorus, and similar formats)
- **Plain-language simplification** — translates medical abbreviations and terminology into everyday English
- **Value interpretation** — compares each result against clinical reference ranges and flags Normal / Abnormal / Positive / Negative status
- **Health recommendations** — generates rule-based, actionable diet and lifestyle suggestions tailored to the user's specific abnormal values
- **Privacy-first** — all processing is done locally; no report data is stored or transmitted

---

## Project Structure

```
agents/
├── document_agent.py        # Extracts raw text from uploaded files (PDF, image, txt)
├── extraction_agent.py      # Parses text into structured test results
├── simplification_agent.py  # Maps medical terms to plain-language explanations
├── interpretation_agent.py  # Classifies values as Normal / Abnormal against reference ranges
└── recommendation_agent.py  # Generates health suggestions based on interpreted results
app.py                       # Streamlit entry point – UI and agent orchestration
requirements.txt             # Python dependencies
```

### Agent Pipeline

```
Uploaded file / pasted text
        │
        ▼
 DocumentAgent          → raw text string
        │
        ▼
 ExtractionAgent        → structured list of {test, value, unit, range}
        │
        ├──► SimplificationAgent  → {medical term: plain explanation}
        │
        ▼
 InterpretationAgent    → list of {test, status, value, meaning}
        │
        ▼
 RecommendationAgent    → list of actionable suggestion strings
```

---

## Supported Test Types

**Quantitative (numeric):** CBC panel (Hemoglobin, WBC, RBC, Platelets, MCV, MCH, MCHC, RDW, NLR …), metabolic panel (Glucose, HbA1c, Creatinine, Urea, BUN, Uric Acid), liver function (SGPT/ALT, SGOT/AST, ALP, Bilirubin, Albumin), lipid panel (Cholesterol, LDL, HDL, Triglycerides, VLDL), thyroid (TSH, T3, T4), vitamins & minerals (Vitamin D, B12, Ferritin, Iron, Calcium, Sodium, Potassium), and more.

**Qualitative (positive/negative):** COVID-19 (SARS-CoV-2 RNA), HBsAg, HIV, HCV, Dengue, Malaria, Typhoid/Widal, VDRL, and related infectious disease markers.

---

## Getting Started

### Prerequisites

- Python 3.9+
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed on your system (required for image-based reports)

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd <repo-directory>

# Install Python dependencies
pip install -r requirements.txt
```

### Running the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | Web UI framework |
| `pdfplumber` | Primary PDF text extraction |
| `PyPDF2` | Fallback PDF text extraction |
| `Pillow` | Image handling for OCR |
| `pytesseract` | OCR engine wrapper (requires Tesseract installed) |

Install all at once:

```bash
pip install -r requirements.txt
```

---

## Usage

1. Open the app in your browser.
2. Either **upload a file** (PDF, PNG, JPG, or TXT) or **paste your report text** into the text area.
3. Click **🔍 Analyze Report**.
4. Review the results:
   - **Test Results** — each test card shows the value, normal range, and a colour-coded Normal/Abnormal badge.
   - **Medical Terms Explained** — plain-English definitions for any jargon found in the report.
   - **Health Suggestions** — practical diet and lifestyle tips based on your specific out-of-range values.
5. Expand **View Extracted Raw Text** at the bottom to verify what the app read from your document.

---

## Limitations

- Reference ranges are based on general adult population guidelines and may not apply to children, pregnant individuals, or patients with specific conditions.
- OCR accuracy for image-based reports depends on scan/photo quality and the Tesseract installation.
- The extraction engine covers common lab formats; highly non-standard or handwritten reports may not parse correctly.
- This tool does not replace professional medical advice.
