import streamlit as st
from agents.document_agent import DocumentAgent
from agents.extraction_agent import ExtractionAgent
from agents.simplification_agent import SimplificationAgent
from agents.interpretation_agent import InterpretationAgent
from agents.recommendation_agent import RecommendationAgent

st.set_page_config(
    page_title="MediAgent – Medical Report Simplifier",
    page_icon="🏥",
    layout="wide"
)

# ── Styling ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    [data-testid="stSidebar"]          { display: none !important; }
    [data-testid="collapsedControl"]   { display: none !important; }

    .main-title   { font-size:2.4rem; font-weight:700; color:#1a4b8c; }
    .sub-title    { font-size:1.1rem; color:#555; margin-bottom:1.5rem; }
    .section-head { font-size:1.2rem; font-weight:600; color:#1a4b8c;
                    border-left:4px solid #1a4b8c; padding-left:10px; margin-top:1.5rem; }
    .card         { background:#f7f9fc; border-radius:10px; padding:1rem 1.2rem;
                    margin-bottom:0.8rem; border:1px solid #dde3ef; }
    .abnormal     { background:#fff3f3; border-left:4px solid #e53e3e; }
    .normal       { background:#f0fff4; border-left:4px solid #38a169; }
    .unknown      { background:#f0f4ff; border-left:4px solid #5a7fcf; }
    .suggestion   { background:#fffbeb; border-left:4px solid #d69e2e; }
    .badge-normal   { color:#276749; background:#c6f6d5; padding:2px 8px;
                      border-radius:12px; font-size:0.8rem; font-weight:600; }
    .badge-abnormal { color:#822727; background:#fed7d7; padding:2px 8px;
                      border-radius:12px; font-size:0.8rem; font-weight:600; }
    .badge-unknown  { color:#2c3e8c; background:#dce7ff; padding:2px 8px;
                      border-radius:12px; font-size:0.8rem; font-weight:600; }
    .badge-positive { color:#822727; background:#fed7d7; padding:2px 8px;
                      border-radius:12px; font-size:0.8rem; font-weight:600; }
    .badge-negative { color:#276749; background:#c6f6d5; padding:2px 8px;
                      border-radius:12px; font-size:0.8rem; font-weight:600; }
</style>
""", unsafe_allow_html=True)

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">🏥 MediAgent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Upload your medical report and get a simple, clear explanation in seconds.</div>', unsafe_allow_html=True)
st.divider()

# ── Input section ─────────────────────────────────────────────────────────────
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown('<div class="section-head">📄 Upload Report</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "png", "jpg", "jpeg", "txt"],
        help="Supported: PDF, Image (PNG/JPG), or plain text file"
    )

with col2:
    st.markdown('<div class="section-head">✍️ Or Paste Report Text</div>', unsafe_allow_html=True)
    pasted_text = st.text_area(
        "Paste your report here",
        height=160,
        placeholder="e.g.\nHemoglobin: 9.2 g/dL (Normal: 12-17)\nBlood Glucose: 130 mg/dL\nMalarial Parasite: Negative\nHIV: Non-Reactive\nWBC: 11,500 cells/uL ..."
    )

analyze_btn = st.button("🔍 Analyze Report", type="primary", use_container_width=True)

# ── Processing ────────────────────────────────────────────────────────────────
if analyze_btn:
    raw_text = ""

    with st.spinner("📂 Reading document…"):
        doc_agent = DocumentAgent()
        if uploaded_file:
            raw_text = doc_agent.extract(uploaded_file)
        elif pasted_text.strip():
            raw_text = pasted_text.strip()
        else:
            st.warning("Please upload a file or paste some report text first.")
            st.stop()

    if not raw_text:
        st.error("Could not extract any text from the uploaded file. Try pasting the text manually.")
        st.stop()

    st.success("✅ Document read successfully!")

    with st.spinner("🔍 Extracting medical data…"):
        ext_agent = ExtractionAgent()
        extracted = ext_agent.extract(raw_text)

    with st.spinner("🧠 Simplifying medical terms…"):
        simp_agent = SimplificationAgent()
        simplified_terms = simp_agent.simplify(raw_text)

    with st.spinner("⚠️ Interpreting values…"):
        interp_agent = InterpretationAgent()
        interpretations = interp_agent.interpret(extracted)

    with st.spinner("💡 Generating health suggestions…"):
        rec_agent = RecommendationAgent()
        recommendations = rec_agent.recommend(interpretations)

    st.divider()
    st.markdown("## 📋 Your Simplified Medical Report")

    r1, r2 = st.columns(2, gap="large")

    with r1:
        st.markdown('<div class="section-head">🧪 Test Results</div>', unsafe_allow_html=True)
        if interpretations:
            import html as _html
            import re as _re
            for item in interpretations:
                status = item["status"]
                value  = item.get("value", "")
                rng    = item.get("range", "")
                meaning = _html.escape(str(item.get("meaning", "")))

                if status == "Abnormal":
                    card_class, badge_class = "abnormal", "badge-abnormal"
                elif status == "Normal":
                    card_class, badge_class = "normal", "badge-normal"
                elif status == "Positive":
                    card_class, badge_class = "abnormal", "badge-positive"
                elif status == "Negative":
                    card_class, badge_class = "normal", "badge-negative"
                else:
                    card_class, badge_class = "unknown", "badge-unknown"

                card_html = (
                    f'<div class="card {card_class}">' +
                    f'<strong>{_html.escape(item["test"])}</strong>' +
                    f'&nbsp;<span class="{badge_class}">{status}</span><br>' +
                    f'<span style="color:#333">Value: <b>{_html.escape(str(value))}</b></span>' +
                    (f'&nbsp;|&nbsp;Normal range: {_html.escape(rng)}' if rng else '') +
                    f'<br><small style="color:#555">{meaning}</small>' +
                    '</div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)
        else:
            st.info("No structured test values were detected. Try pasting text with test name and values.")

        st.markdown('<div class="section-head">📖 Medical Terms Explained</div>', unsafe_allow_html=True)
        if simplified_terms:
            for term, explanation in simplified_terms.items():
                st.markdown(f"""
                <div class="card">
                    <strong>{term}</strong><br>
                    <small style="color:#555">{explanation}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No complex medical terms found.")

    with r2:
        st.markdown('<div class="section-head">💡 Health Suggestions & Precautions</div>', unsafe_allow_html=True)
        if recommendations:
            import re as _re
            for rec in recommendations:
                rec_html = _re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', rec)
                rec_html = rec_html.replace('\n', '<br>')
                st.markdown(f'<div class="card suggestion">{rec_html}</div>',
                            unsafe_allow_html=True)
        else:
            st.success("All values appear normal. Maintain your healthy lifestyle!")

    with st.expander("📄 View Extracted Raw Text"):
        st.text(raw_text)

    st.divider()
    st.caption("⚠️ MediAgent is for informational purposes only. Always consult a qualified doctor for diagnosis and treatment.")
    st.caption("🔒 Your report data is processed locally and never stored.")