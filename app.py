import streamlit as st
from pdf_reader import extract_text
from analyzer import analyze_resume, score_resume, list_available_models, DEFAULT_MODEL


# ------------------ Page Configuration ------------------

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🤖",
    layout="wide",
)


# ------------------ Sidebar ------------------

with st.sidebar:
    st.header("⚙️ Settings")

    available_models = list_available_models()
    model = st.selectbox(
        "Ollama model",
        options=available_models,
        index=available_models.index(DEFAULT_MODEL) if DEFAULT_MODEL in available_models else 0,
        help="Pull more models locally with `ollama pull <model>`.",
    )

    target_role = st.text_input(
        "Target role (optional)",
        placeholder="e.g. Senior Backend Engineer",
        help="Tailors the recommendations to a specific job.",
    )

    st.divider()
    st.caption(
        "Runs 100% locally via [Ollama](https://ollama.com) — "
        "your resume never leaves your machine."
    )


# ------------------ Header ------------------

st.title("📄 AI Resume Analyzer")
st.markdown(
    "Upload a PDF resume to get an AI-powered breakdown of skills, "
    "strengths, gaps, and career recommendations — powered by a local "
    "Gemma model through Ollama."
)

st.divider()


# ------------------ Session State ------------------

if "resume_text" not in st.session_state:
    st.session_state.resume_text = None
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None


# ------------------ File Upload ------------------

uploaded_file = st.file_uploader("Upload Resume", type=["pdf"])

if uploaded_file:
    with st.spinner("Reading resume..."):
        st.session_state.resume_text = extract_text(uploaded_file)

    if st.session_state.resume_text:
        st.success(f"Resume loaded — {len(st.session_state.resume_text.split())} words extracted.")

        with st.expander("📄 Resume Preview"):
            st.text(st.session_state.resume_text[:1500] + ("..." if len(st.session_state.resume_text) > 1500 else ""))


# ------------------ Analysis ------------------

if st.session_state.resume_text:
    col1, col2 = st.columns([1, 1])
    analyze_clicked = col1.button("🔍 Analyze Resume", use_container_width=True, type="primary")
    score_clicked = col2.button("📊 Quick Score", use_container_width=True)

    if analyze_clicked:
        with st.spinner(f"Generating analysis with {model}..."):
            st.session_state.analysis_result = analyze_resume(
                st.session_state.resume_text, target_role=target_role, model=model
            )

    if score_clicked:
        with st.spinner("Scoring resume..."):
            score_data = score_resume(st.session_state.resume_text, model=model)

        if score_data.get("score") is not None:
            score = score_data["score"]
            st.metric("Resume Score", f"{score}/100")
            st.progress(score / 100)
            st.caption(score_data.get("one_line_reason", ""))
            ats = score_data.get("ats_friendly")
            if ats is not None:
                st.info(f"ATS-friendly: {'✅ Yes' if ats else '⚠️ Needs work'}")
        else:
            st.warning("Couldn't compute a score this time — try again.")

    if st.session_state.analysis_result:
        st.divider()
        st.subheader("📋 Analysis Result")
        st.markdown(st.session_state.analysis_result)

        st.download_button(
            label="⬇️ Download Report",
            data=st.session_state.analysis_result,
            file_name="resume_analysis.md",
            mime="text/markdown",
            use_container_width=True,
        )
else:
    st.info("👆 Upload a PDF resume to get started.")