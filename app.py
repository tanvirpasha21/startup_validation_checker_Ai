import streamlit as st
from ai_engine import generate_questions, generate_feedback
from lead_manager import save_lead

st.set_page_config(page_title="AI Startup Validator", layout="centered")

# ---------- SESSION STATE ----------
if "step" not in st.session_state:
    st.session_state.step = 1

if "questions" not in st.session_state:
    st.session_state.questions = []

if "responses" not in st.session_state:
    st.session_state.responses = {}

if "viability" not in st.session_state:
    st.session_state.viability = None

if "feedback" not in st.session_state:
    st.session_state.feedback = None


st.title("🚀 AI Startup Idea Validator")
st.caption("Validate your idea like a VC.")


# =====================
# STEP 1
# =====================
if st.session_state.step == 1:

    industry = st.selectbox(
        "Industry",
        ["Tech", "Food & Beverage", "Health & Fitness", "FinTech", "AI", "Other"]
    )

    product_type = st.text_input("Product Type")
    email = st.text_input("Email")

    if st.button("Start Evaluation", use_container_width=True):

        if not product_type or not email:
            st.error("Please complete all fields.")
            st.stop()

        with st.spinner("Generating evaluation questions..."):
            questions = generate_questions(industry, product_type)

        if not questions:
            st.error("Failed to generate questions. Check API key or model.")
            st.stop()

        st.session_state.industry = industry
        st.session_state.product_type = product_type
        st.session_state.email = email
        st.session_state.questions = questions
        st.session_state.responses = {q: 3 for q in questions}
        st.session_state.step = 2
        st.rerun()


# =====================
# STEP 2
# =====================
elif st.session_state.step == 2:

    st.header("Evaluate Your Startup")

    for q in st.session_state.questions:
        st.session_state.responses[q] = st.slider(q, 0, 5, 3)

    if st.button("Generate My Report", use_container_width=True):

        if not st.session_state.responses:
            st.error("No questions found. Restart evaluation.")
            st.stop()

        total_score = sum(st.session_state.responses.values())
        max_score = len(st.session_state.responses) * 5

        if max_score == 0:
            st.error("Invalid evaluation data.")
            st.stop()

        viability = round((total_score / max_score) * 100, 2)

        with st.spinner("Generating AI feedback..."):
            feedback = generate_feedback(
                st.session_state.responses,
                st.session_state.industry,
                st.session_state.product_type,
                viability
            )

        st.session_state.viability = viability
        st.session_state.feedback = feedback

        save_lead(
            st.session_state.email,
            st.session_state.industry,
            st.session_state.product_type,
            viability,
            feedback
        )

        st.session_state.step = 3
        st.rerun()


# =====================
# STEP 3
# =====================
elif st.session_state.step == 3:

    score = st.session_state.viability

    st.metric("Startup Viability Score", f"{score}%")
    st.progress(score / 100)

    st.markdown("## Strategic Feedback")
    st.write(st.session_state.feedback)

    if st.button("Start New Evaluation", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()
