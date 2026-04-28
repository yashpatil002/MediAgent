"""
RecommendationAgent
────────────────────
Reads the interpreted test results and generates practical,
plain-language health suggestions and precautions.
"""

# ── Rule-based suggestion map ─────────────────────────────────────────────────
# key: substring that may appear in test name (lower-case)
# value: (condition_fn, suggestion_text)
#   condition_fn receives the numeric value and returns True if the suggestion applies.

SUGGESTIONS = [
    # ── Anaemia ──────────────────────────────────────────────────────────────
    {
        "match": ["hemoglobin", "haemoglobin"],
        "low": (
            "🍖 Increase iron-rich foods: red meat, spinach, lentils, and fortified cereals.\n"
            "🍊 Pair iron foods with Vitamin C (orange juice) to boost absorption.\n"
            "🩺 Consult a doctor to rule out bleeding, deficiency, or chronic illness."
        ),
        "high": (
            "💧 Stay well-hydrated – dehydration can falsely elevate haemoglobin.\n"
            "🩺 Very high values may need further blood tests; consult your doctor."
        ),
    },
    {
        "match": ["rbc", "red blood cell"],
        "low": (
            "🥦 Ensure your diet includes folate (leafy greens) and B12 (dairy, eggs, meat).\n"
            "🩺 Discuss possible anaemia causes with your doctor."
        ),
        "high": (
            "💧 Drink plenty of water – dehydration raises RBC counts.\n"
            "🚭 Avoid smoking; it increases red blood cell production abnormally."
        ),
    },
    {
        "match": ["ferritin", "serum iron"],
        "low": (
            "🥩 Eat iron-rich foods: lean meat, beans, tofu, and fortified cereals.\n"
            "☕ Avoid tea/coffee immediately after meals – they block iron absorption.\n"
            "💊 Ask your doctor about iron supplements if diet changes aren't enough."
        ),
        "high": (
            "🩺 High ferritin can indicate inflammation or iron overload; see your doctor.\n"
            "🚫 Avoid iron supplements unless prescribed."
        ),
    },

    # ── Blood sugar ───────────────────────────────────────────────────────────
    {
        "match": ["glucose", "blood sugar", "fasting glucose"],
        "low": (
            "🍬 Eat small, frequent meals to maintain stable blood sugar levels.\n"
            "🚫 Avoid skipping meals, especially breakfast.\n"
            "🩺 If you experience dizziness or sweating, seek immediate medical attention."
        ),
        "high": (
            "🥗 Follow a low-glycaemic diet: avoid sugary drinks, white rice, and processed foods.\n"
            "🏃 Exercise regularly – 30 minutes of walking daily helps lower blood sugar.\n"
            "💧 Stay hydrated; drink 8–10 glasses of water daily.\n"
            "🩺 Monitor your blood sugar regularly and consult a doctor about diabetes screening."
        ),
    },
    {
        "match": ["hba1c"],
        "low": (""),  # Low HbA1c is rarely clinically significant without symptoms
        "high": (
            "📉 Work with your doctor to create a diabetes management plan.\n"
            "🍽️ Reduce refined carbohydrates and sugars; choose whole grains and vegetables.\n"
            "🏃 Aim for at least 150 minutes of moderate exercise per week.\n"
            "⚖️ Losing even 5–10% of body weight can significantly improve blood sugar control.\n"
            "💊 Do not stop or change diabetes medications without medical advice."
        ),
    },

    # ── Kidney ────────────────────────────────────────────────────────────────
    {
        "match": ["creatinine", "urea", "bun"],
        "low": "",
        "high": (
            "💧 Drink at least 2–3 litres of water per day to support kidney function.\n"
            "🥩 Reduce high-protein foods (red meat) if creatinine is elevated.\n"
            "🚫 Avoid NSAIDs (ibuprofen, aspirin) – they can further damage kidneys.\n"
            "🩺 Follow up with a nephrologist (kidney specialist) if levels are persistently high."
        ),
    },
    {
        "match": ["uric acid"],
        "low": "",
        "high": (
            "🍺 Avoid alcohol, especially beer – it significantly raises uric acid.\n"
            "🥩 Limit purine-rich foods: organ meats, shellfish, sardines, and red meat.\n"
            "💧 Drink plenty of water to help flush uric acid through the kidneys.\n"
            "🩺 If you have joint pain, consult a doctor – gout treatment may be needed."
        ),
    },

    # ── Liver ─────────────────────────────────────────────────────────────────
    {
        "match": ["alt", "ast", "sgpt", "sgot", "bilirubin"],
        "low": "",
        "high": (
            "🚫 Avoid alcohol completely – it is directly toxic to liver cells.\n"
            "💊 Do not take medications or supplements without medical advice.\n"
            "🥦 Eat a balanced diet with lots of vegetables, and limit fatty foods.\n"
            "🩺 Consult a gastroenterologist or hepatologist for further evaluation."
        ),
    },

    # ── Lipids / Heart ────────────────────────────────────────────────────────
    {
        "match": ["cholesterol", "ldl", "triglyceride"],
        "low": "",
        "high": (
            "🥑 Eat heart-healthy fats: avocado, olive oil, nuts, and fatty fish.\n"
            "🚫 Reduce saturated fats (butter, cheese, fried food) and trans fats.\n"
            "🏃 Regular aerobic exercise helps lower LDL and triglycerides.\n"
            "🚭 Quit smoking – it lowers HDL (good cholesterol) and damages arteries.\n"
            "🩺 Discuss statin therapy with your doctor if lifestyle changes aren't enough."
        ),
    },
    {
        "match": ["hdl"],
        "low": (
            "🏃 Exercise is the most effective way to raise HDL cholesterol.\n"
            "🚭 Quitting smoking can significantly improve HDL levels.\n"
            "🥑 Include healthy fats (olive oil, nuts, fish) in your diet."
        ),
        "high": "",
    },

    # ── Thyroid ───────────────────────────────────────────────────────────────
    {
        "match": ["tsh"],
        "low": (
            "🩺 Low TSH may mean an overactive thyroid – consult an endocrinologist.\n"
            "⚠️ Symptoms may include weight loss, fast heartbeat, and anxiety.\n"
            "💊 Do not change thyroid medication without medical supervision."
        ),
        "high": (
            "🩺 High TSH suggests an underactive thyroid – consult an endocrinologist.\n"
            "😴 You may feel tired, cold, or gain weight – these are common symptoms.\n"
            "💊 Thyroid hormone replacement (levothyroxine) is often prescribed."
        ),
    },

    # ── Vitamins ──────────────────────────────────────────────────────────────
    {
        "match": ["vitamin d"],
        "low": (
            "☀️ Get 15–20 minutes of sunlight exposure daily (without sunscreen on arms/legs).\n"
            "🐟 Eat Vitamin D-rich foods: fatty fish, egg yolks, and fortified milk.\n"
            "💊 Ask your doctor about Vitamin D3 supplements (typically 1000–2000 IU/day)."
        ),
        "high": "",
    },
    {
        "match": ["vitamin b12"],
        "low": (
            "🥩 Eat B12-rich foods: meat, fish, dairy, and eggs.\n"
            "🌱 If vegan/vegetarian, B12 supplements are essential.\n"
            "💊 Severe deficiency may require B12 injections – consult your doctor."
        ),
        "high": "",
    },

    # ── Blood pressure markers ────────────────────────────────────────────────
    {
        "match": ["sodium"],
        "low": (
            "🧂 Add a small amount of extra salt to your diet if not hypertensive.\n"
            "🩺 Very low sodium can be serious; consult a doctor immediately."
        ),
        "high": (
            "🧂 Reduce salt intake – aim for less than 5g/day (about 1 teaspoon).\n"
            "💧 Increase water intake to help flush excess sodium.\n"
            "🥦 Eat more potassium-rich foods (banana, spinach) to balance sodium."
        ),
    },
    {
        "match": ["potassium"],
        "low": (
            "🍌 Eat potassium-rich foods: bananas, sweet potatoes, spinach, and oranges.\n"
            "💊 Do not self-supplement potassium without medical supervision.\n"
            "🩺 Very low potassium can affect the heart; seek medical advice promptly."
        ),
        "high": (
            "🚫 Avoid high-potassium foods: bananas, oranges, potatoes, and tomatoes.\n"
            "🩺 High potassium can be dangerous for the heart; consult your doctor urgently."
        ),
    },

    # ── WBC / Infection ───────────────────────────────────────────────────────
    {
        "match": ["wbc", "white blood cell", "leukocyte"],
        "low": (
            "🦠 Low WBC means your immune system may be weak – avoid crowds and sick contacts.\n"
            "🧼 Wash hands frequently; practice good hygiene.\n"
            "🩺 This may be caused by medication, viral infections, or bone marrow issues."
        ),
        "high": (
            "🩺 High WBC usually means your body is fighting an infection.\n"
            "💧 Rest and stay hydrated while your immune system works.\n"
            "🌡️ Monitor for fever; seek urgent care if temperature exceeds 38.5 °C."
        ),
    },

    # ── Inflammation ──────────────────────────────────────────────────────────
    {
        "match": ["crp", "esr"],
        "low": "",
        "high": (
            "🩺 Elevated inflammatory markers may indicate infection, autoimmune disease, or injury.\n"
            "😴 Rest and avoid strenuous activity until a diagnosis is made.\n"
            "🚫 Do not ignore persistent high CRP/ESR – further testing may be needed."
        ),
    },
]

# ── Qualitative test suggestions ─────────────────────────────────────────────
# key: substring that may appear in test name (lower-case)
# value: dict with "positive" and "negative" suggestion text
QUALITATIVE_SUGGESTIONS = [
    {
        "match": ["sars-cov", "covid", "rdrp", "e gene", "sars cov"],
        "positive": (
            "🦠 **You have tested positive for COVID-19.**\n"
            "🏠 Isolate immediately at home for at least 5 days to avoid spreading the virus.\n"
            "😷 Wear a well-fitted mask around others, even at home.\n"
            "💧 Stay hydrated and rest as much as possible.\n"
            "🌡️ Monitor your temperature, oxygen levels (SpO2 should stay above 94%), and breathing.\n"
            "🩺 Contact your doctor, especially if you have high fever, difficulty breathing, or chest pain.\n"
            "💊 Do not take antibiotics — COVID-19 is a virus, not a bacterial infection."
        ),
        "negative": (
            "✅ **Your COVID-19 test is Negative.**\n"
            "😷 Continue wearing a mask in crowded or poorly ventilated spaces.\n"
            "🧼 Maintain regular handwashing and good hygiene habits.\n"
            "⚠️ A single negative test does not fully rule out infection if symptoms are present — retest if needed.\n"
            "💉 Stay up to date with COVID-19 vaccinations for continued protection."
        ),
    },
    {
        "match": ["hbsag", "hepatitis b"],
        "positive": (
            "🦠 **HBsAg Positive indicates a Hepatitis B infection.**\n"
            "🩺 Consult a gastroenterologist or hepatologist immediately.\n"
            "🚫 Avoid alcohol — it accelerates liver damage.\n"
            "💉 Ensure close contacts and family members are vaccinated against Hepatitis B.\n"
            "🔬 Further tests (HBeAg, Viral Load, Liver Function) are usually needed."
        ),
        "negative": (
            "✅ **HBsAg Negative — no active Hepatitis B infection detected.**\n"
            "💉 If you haven't been vaccinated against Hepatitis B, consider getting vaccinated."
        ),
    },
    {
        "match": ["hiv"],
        "positive": (
            "🦠 **HIV Reactive — please consult a doctor immediately for confirmatory testing.**\n"
            "🩺 A reactive screening result must be confirmed with additional tests (Western Blot, viral load).\n"
            "💊 Effective antiretroviral therapy (ART) allows people with HIV to live long, healthy lives.\n"
            "🔒 Practice safe sex to prevent transmission to others."
        ),
        "negative": (
            "✅ **HIV Non-Reactive — no HIV antibodies detected.**\n"
            "🔒 Continue practising safe sex and regular screening if at risk."
        ),
    },
    {
        "match": ["dengue"],
        "positive": (
            "🦠 **Dengue Positive — consult a doctor immediately.**\n"
            "🛏️ Rest completely and avoid physical exertion.\n"
            "💧 Drink plenty of fluids (ORS, coconut water, juices) to stay hydrated.\n"
            "🚫 Avoid aspirin and ibuprofen — they increase bleeding risk. Use paracetamol for fever.\n"
            "🌡️ Monitor platelet count daily as it can drop rapidly in dengue."
        ),
        "negative": (
            "✅ **Dengue Negative — dengue antigen not detected.**\n"
            "🦟 Use mosquito repellents and nets to prevent future exposure."
        ),
    },
    {
        "match": ["malaria", "malarial", "parasite"],
        "positive": (
            "🦠 **Malarial parasite detected — seek medical treatment immediately.**\n"
            "💊 Antimalarial medications are very effective when started early.\n"
            "🛏️ Rest and avoid physical exertion during treatment.\n"
            "💧 Stay well hydrated and monitor for high fever spikes."
        ),
        "negative": (
            "✅ **Malarial parasite not detected.**\n"
            "🦟 Use mosquito repellents, nets, and wear full-sleeve clothing in risk areas."
        ),
    },
    {
        "match": ["typhoid", "widal"],
        "positive": (
            "🦠 **Typhoid positive — consult a doctor for antibiotic treatment.**\n"
            "🍚 Eat soft, easily digestible foods: khichdi, rice, and boiled vegetables.\n"
            "💧 Drink boiled or filtered water only.\n"
            "🚫 Avoid spicy, oily, or raw foods during illness."
        ),
        "negative": (
            "✅ **Typhoid test Negative.**\n"
            "🍽️ Maintain food and water hygiene to prevent enteric infections."
        ),
    },
]

GENERAL_ADVICE = [
    "💧 Drink 8–10 glasses of water daily for overall health.",
    "🥗 Eat a balanced diet rich in fruits, vegetables, and whole grains.",
    "🏃 Aim for at least 30 minutes of moderate exercise most days.",
    "😴 Get 7–8 hours of quality sleep each night.",
    "🩺 Schedule regular check-ups with your doctor, even when feeling well.",
    "⚠️ MediAgent is for informational purposes only. Always consult a qualified doctor for diagnosis and treatment.",
]


class RecommendationAgent:
    def recommend(self, interpretations: list) -> list:
        """
        Returns a list of suggestion strings based on abnormal test values.
        Always appends general lifestyle advice.
        """
        suggestions = []
        seen = set()

        for item in interpretations:
            test_lower = item["test"].lower()
            status     = item["status"]

            # ── Qualitative results (Positive / Negative) ─────────────────────
            if status in ("Positive", "Negative"):
                direction = status.lower()  # "positive" or "negative"
                for rule in QUALITATIVE_SUGGESTIONS:
                    if not any(kw in test_lower for kw in rule["match"]):
                        continue
                    suggestion_text = rule.get(direction, "")
                    if suggestion_text and suggestion_text not in seen:
                        seen.add(suggestion_text)
                        suggestions.append(suggestion_text)
                    break
                continue

            # ── Numerical abnormal results ────────────────────────────────────
            if status != "Abnormal":
                continue

            value_str = item["value"].split()[0]
            try:
                value = float(value_str.replace(",", ""))
            except ValueError:
                continue

            for rule in SUGGESTIONS:
                if not any(kw in test_lower for kw in rule["match"]):
                    continue

                meaning = item.get("meaning", "").lower()
                is_low  = "below" in meaning or "low" in meaning[:30]
                suggestion_text = rule["low"] if is_low else rule["high"]

                if suggestion_text and suggestion_text not in seen:
                    seen.add(suggestion_text)
                    suggestions.append(f"**{item['test']}** ({item['value']}) – {'Low' if is_low else 'High'}\n{suggestion_text}")
                break

        # Always add general advice
        for advice in GENERAL_ADVICE:
            suggestions.append(advice)

        return suggestions