"""
SimplificationAgent
────────────────────
Scans raw text for known medical/biological terms and returns
plain-language explanations for each one found.
"""

import re

# ── Medical term dictionary ───────────────────────────────────────────────────
MEDICAL_TERMS = {
    # Blood / CBC
    "hemoglobin":        "A protein in red blood cells that carries oxygen throughout your body.",
    "hematocrit":        "The percentage of your blood made up of red blood cells.",
    "platelet":          "Tiny blood cells that help your blood clot when you're injured.",
    "leukocyte":         "White blood cells – your body's soldiers that fight infections.",
    "erythrocyte":       "Red blood cells that transport oxygen from your lungs to your organs.",
    "wbc":               "White Blood Cells – part of your immune system that fights infection.",
    "rbc":               "Red Blood Cells – carry oxygen and give blood its red colour.",
    "mcv":               "Mean Corpuscular Volume – the average size of your red blood cells.",
    "mch":               "Mean Corpuscular Haemoglobin – average amount of haemoglobin per red blood cell.",
    "mchc":              "Mean Corpuscular Haemoglobin Concentration – how concentrated the haemoglobin is in each cell.",
    "neutrophil":        "A type of white blood cell that is the first responder to infection.",
    "lymphocyte":        "White blood cells that remember past infections and produce antibodies.",
    "monocyte":          "White blood cells that clean up dead cells and fight certain infections.",
    "eosinophil":        "White blood cells involved in allergic reactions and fighting parasites.",
    "basophil":          "Rare white blood cells involved in inflammatory responses.",
    "esr":               "Erythrocyte Sedimentation Rate – a test that shows whether inflammation is present.",
    "crp":               "C-Reactive Protein – a marker that rises when there is inflammation or infection.",

    # Metabolic / diabetes
    "glucose":           "Blood sugar – the main energy source for your body's cells.",
    "hba1c":             "Glycated haemoglobin – shows your average blood sugar level over the past 2–3 months.",
    "insulin":           "A hormone made by the pancreas that helps sugar enter your cells.",
    "creatinine":        "A waste product filtered by your kidneys; high levels may indicate kidney problems.",
    "urea":              "Another waste product your kidneys remove from the blood.",
    "bun":               "Blood Urea Nitrogen – measures how well your kidneys are working.",
    "gfr":               "Glomerular Filtration Rate – how well your kidneys filter waste per minute.",
    "uric acid":         "A waste product from breaking down purines; high levels can cause gout.",

    # Liver
    "alt":               "Alanine Aminotransferase – a liver enzyme; high levels may signal liver damage.",
    "ast":               "Aspartate Aminotransferase – an enzyme found in liver and heart cells.",
    "alp":               "Alkaline Phosphatase – an enzyme in the liver and bones.",
    "bilirubin":         "A yellow substance made when red blood cells break down; high levels cause jaundice.",
    "albumin":           "A protein made by the liver; low levels can indicate liver or kidney problems.",
    "sgpt":              "Same as ALT – a liver enzyme used to detect liver damage.",
    "sgot":              "Same as AST – an enzyme used to check liver and heart health.",

    # Lipid / cardiac
    "cholesterol":       "A fatty substance in your blood; too much can clog arteries.",
    "ldl":               "Low-Density Lipoprotein – 'bad' cholesterol that can block blood vessels.",
    "hdl":               "High-Density Lipoprotein – 'good' cholesterol that helps remove bad cholesterol.",
    "triglyceride":      "A type of fat in your blood; high levels increase heart disease risk.",
    "vldl":              "Very Low-Density Lipoprotein – carries triglycerides; contributes to plaque build-up.",
    "troponin":          "A protein released when heart muscle is damaged; used to detect heart attacks.",

    # Thyroid
    "tsh":               "Thyroid Stimulating Hormone – controls how active your thyroid gland is.",
    "t3":                "Triiodothyronine – an active thyroid hormone that regulates metabolism.",
    "t4":                "Thyroxine – the main hormone produced by the thyroid gland.",
    "hypothyroid":       "Underactive thyroid – the gland produces too little hormone, causing fatigue.",
    "hyperthyroid":      "Overactive thyroid – the gland produces too much hormone, causing weight loss.",

    # Vitamins / minerals
    "vitamin d":         "A vitamin essential for strong bones and a healthy immune system.",
    "vitamin b12":       "A vitamin needed for nerve function and making red blood cells.",
    "ferritin":          "A protein that stores iron in your body; low levels indicate iron deficiency.",
    "serum iron":        "The amount of iron circulating in your blood.",
    "calcium":           "A mineral vital for strong bones, teeth, and normal muscle and nerve function.",
    "sodium":            "An electrolyte that controls fluid balance and blood pressure.",
    "potassium":         "An electrolyte important for heart and muscle function.",
    "magnesium":         "A mineral involved in hundreds of body processes including energy production.",

    # Urinalysis
    "proteinuria":       "Protein in the urine – can be a sign of kidney damage.",
    "hematuria":         "Blood in the urine – may indicate infection, stones, or kidney issues.",
    "glucosuria":        "Sugar in the urine – often a sign of uncontrolled diabetes.",
    "specific gravity":  "A measure of how concentrated your urine is; shows kidney function.",
    "nitrites":          "Presence in urine usually indicates a bacterial urinary tract infection.",

    # General / common
    "hypertension":      "High blood pressure – the force of blood against artery walls is too high.",
    "hypotension":       "Low blood pressure – can cause dizziness and fainting.",
    "anemia":            "A condition where you don't have enough healthy red blood cells to carry oxygen.",
    "tachycardia":       "A heart rate that is faster than normal (above 100 beats per minute).",
    "bradycardia":       "A heart rate that is slower than normal (below 60 beats per minute).",
    "edema":             "Swelling caused by excess fluid trapped in body tissues.",
    "dyspnea":           "Difficulty breathing or shortness of breath.",
    "prognosis":         "The likely outcome or course of a disease.",
    "benign":            "Not cancerous – a benign growth does not spread to other parts of the body.",
    "malignant":         "Cancerous – a malignant tumour can grow and spread.",
    "acute":             "Sudden onset and short duration – e.g., an acute infection appears quickly.",
    "chronic":           "Long-lasting condition that develops slowly over time.",
    "sepsis":            "A life-threatening reaction to infection where the body starts to damage its own organs.",
    "fibrosis":          "Excess scar tissue that forms when organs try to repair themselves.",
    "inflammation":      "Your body's natural response to injury or infection – causes redness, heat, swelling.",
    "antibody":          "A protein made by your immune system to recognise and fight specific germs.",
    "antigen":           "A substance (often on a germ) that triggers your immune system to react.",
    "pathogen":          "A microorganism (virus, bacteria, fungus) that causes disease.",
    "ct scan":           "Computed Tomography – an X-ray technique that creates detailed cross-section images.",
    "mri":               "Magnetic Resonance Imaging – uses magnets and radio waves to create detailed body images.",
    "ecg":               "Electrocardiogram – records the electrical activity of your heart.",
    "echocardiogram":    "An ultrasound scan of the heart to check its structure and how well it pumps.",
}


class SimplificationAgent:
    def simplify(self, text: str) -> dict:
        """
        Scans the text for known medical terms (case-insensitive)
        and returns {term: plain_language_explanation} for each match.
        """
        text_lower = text.lower()
        found = {}

        for term, explanation in MEDICAL_TERMS.items():
            # Use word boundary matching where possible
            pattern = r"\b" + re.escape(term) + r"\b"
            if re.search(pattern, text_lower):
                # Display with title-case key
                display_key = term.upper() if len(term) <= 4 else term.title()
                found[display_key] = explanation

        return found
