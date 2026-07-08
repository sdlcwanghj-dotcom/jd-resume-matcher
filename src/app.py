"""
JD-Resume Matcher — Streamlit Application

An interactive web application that uses LLM-powered analysis to evaluate
how well a candidate's resume matches a job description.

Features:
  - Role-prompted AI analysis (recruitment expert persona)
  - Multi-dimensional scoring (tech stack, project experience, soft skills)
  - Structured results with strengths, weaknesses, and actionable suggestions
  - One-click sample data loading
  - Configurable LLM provider (OpenAI-compatible APIs)
"""

import os
import json
from typing import Optional

import streamlit as st
from dotenv import load_dotenv

from src.prompt_engine import build_analysis_messages, get_technique_summary
from src.llm_client import LLMClient, LLMClientError

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="JD-Resume Matcher",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------
if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []

# ---------------------------------------------------------------------------
# Sidebar: Configuration & Information
# ---------------------------------------------------------------------------
load_dotenv()

with st.sidebar:
    st.title("⚙️ Configuration")

    with st.expander("🔑 API Settings", expanded=True):
        api_key = st.text_input(
            "API Key",
            type="password",
            value=os.getenv("LLM_API_KEY", ""),
            help="Your LLM API key (stored in session only)",
        )
        api_base = st.text_input(
            "API Base URL",
            value=os.getenv("LLM_API_BASE", "https://api.openai.com/v1"),
            help="OpenAI-compatible API endpoint",
        )
        model = st.text_input(
            "Model Name",
            value=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            help="Model identifier (e.g., gpt-4o-mini, deepseek-chat)",
        )
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=0.3,
            step=0.1,
            help="Lower = more deterministic output",
        )

    st.divider()

    with st.expander("🧠 Prompt Engineering Techniques", expanded=False):
        prompt_info = get_technique_summary()
        for tech in prompt_info["techniques"]:
            st.markdown(f"- {tech}")

        st.markdown("---")
        st.markdown("**📋 Version History**")
        for entry in prompt_info["changelog"]:
            st.markdown(f"**{entry['version']}**")
            st.caption(f"Change: {entry['changes']}")
            if entry.get("issues") and entry["issues"] != "None":
                st.caption(f"Issue: {entry['issues']}")

    st.divider()

    # Quick load sample data
    st.markdown("**📥 Quick Start**")
    if st.button("Load Sample Data", use_container_width=True, type="secondary"):
        st.session_state.jd_text = SAMPLE_JD
        st.session_state.resume_text = SAMPLE_RESUME
        st.rerun()

    # History section
    if st.session_state.analysis_history:
        st.divider()
        st.markdown("**📜 Analysis History**")
        for i, entry in enumerate(st.session_state.analysis_history[-5:]):
            st.caption(f"{i+1}. Score: {entry}/100")

# ---------------------------------------------------------------------------
# Main Interface
# ---------------------------------------------------------------------------
st.title("🎯 JD-Resume Matcher")
st.markdown(
    "Paste a job description and a resume below, then let AI analyze "
    "their **match score**, **strengths**, **weaknesses**, and **improvement suggestions**."
)

input_col1, input_col2 = st.columns(2, gap="medium")

with input_col1:
    jd_text = st.text_area(
        "📋 Job Description",
        value=st.session_state.get("jd_text", ""),
        height=350,
        placeholder="Paste the job description here...",
        help="Enter the full job posting text",
    )

with input_col2:
    resume_text = st.text_area(
        "👤 Resume / CV",
        value=st.session_state.get("resume_text", ""),
        height=350,
        placeholder="Paste the candidate's resume here...",
        help="Enter the candidate's resume or CV text",
    )

# Analyze button
col_btn_1, col_btn_2, col_btn_3 = st.columns([1, 2, 1])
with col_btn_2:
    analyze_clicked = st.button(
        "🚀 Analyze Match",
        type="primary",
        use_container_width=True,
        disabled=not (jd_text.strip() and resume_text.strip()),
    )

# ---------------------------------------------------------------------------
# Analysis & Results
# ---------------------------------------------------------------------------
if analyze_clicked:
    if not api_key:
        st.error("❌ Please configure your API Key in the sidebar.")
        st.stop()

    with st.spinner("🤔 AI recruitment expert is analyzing..."):
        try:
            # Build prompt
            messages = build_analysis_messages(jd_text, resume_text)

            # Initialize client and call API
            client = LLMClient(
                api_key=api_key,
                base_url=api_base,
                model=model,
                temperature=temperature,
            )
            result = client.analyze(messages)

            # Store in history
            st.session_state.analysis_history.append(result.match_score)

            # -------------------------------------------------------------------
            # Display Results
            # -------------------------------------------------------------------
            st.divider()
            st.header("📊 Analysis Results")

            # --- Match Score Card ---
            score = result.match_score
            if score >= 70:
                score_emoji = "🟢"
                score_label = "Strong Match"
            elif score >= 40:
                score_emoji = "🟡"
                score_label = "Partial Match"
            else:
                score_emoji = "🔴"
                score_label = "Low Match"

            score_col, detail_col = st.columns([1, 2], gap="large")

            with score_col:
                st.markdown(
                    f"""
                    <div style="
                        text-align: center;
                        padding: 25px;
                        border-radius: 12px;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    ">
                        <div style="color: white; font-size: 16px;">{score_emoji} {score_label}</div>
                        <div style="color: white; font-size: 72px; font-weight: 700; margin: 10px 0;">{score}</div>
                        <div style="color: rgba(255,255,255,0.8); font-size: 18px;">out of 100</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with detail_col:
                st.subheader("📈 Dimension Scores")
                dims = result.detailed_scores
                dim_labels = {
                    "technical_stack": "Technical Stack",
                    "project_experience": "Project Experience",
                    "soft_skills": "Soft Skills",
                }
                sub_cols = st.columns(3)
                for i, (dim_name, dim_value) in enumerate(dims.model_dump().items()):
                    with sub_cols[i]:
                        st.metric(
                            label=dim_labels.get(dim_name, dim_name),
                            value=f"{dim_value}/100",
                            delta=None,
                        )

            # --- Strengths & Weaknesses ---
            st.divider()
            sw_col1, sw_col2 = st.columns(2, gap="large")

            with sw_col1:
                st.subheader("✅ Strengths")
                if result.strengths:
                    for s in result.strengths:
                        st.success(s)
                else:
                    st.info("No strengths identified.")

            with sw_col2:
                st.subheader("⚠️ Weaknesses / Gaps")
                if result.weaknesses:
                    for w in result.weaknesses:
                        st.error(w)
                else:
                    st.info("No significant weaknesses identified.")

            # --- Suggestions ---
            st.divider()
            st.subheader("💡 Improvement Suggestions")
            if result.suggestions:
                for s in result.suggestions:
                    st.info(s)
            else:
                st.info("No suggestions available.")

            # --- Summary ---
            if result.summary:
                st.divider()
                st.subheader("📝 Summary")
                st.markdown(f"> {result.summary}")

            # --- Raw Output (Debug) ---
            with st.expander("🔧 View Raw JSON Output"):
                st.json(result.model_dump())

        except LLMClientError as e:
            st.error(f"❌ {e}")
        except Exception as e:
            st.error(f"❌ An unexpected error occurred: {e}")

# ---------------------------------------------------------------------------
# Footer: Technical Explanation
# ---------------------------------------------------------------------------
st.divider()
with st.expander("🧠 How This Works — Prompt Engineering Breakdown"):
    st.markdown("""
    ### 1. Role Prompting
    The AI is assigned a **senior recruitment expert** persona with behavioral constraints
    to ensure objective, specific, and actionable analysis.

    ### 2. Few-shot Learning
    Two complete analysis examples (backend and frontend roles) are injected before the real
    query. This teaches the model the expected analysis dimensions and output style.

    ### 3. Structured Output
    - **Prompt-level**: A JSON schema template is included in the user message
    - **API-level**: `response_format={"type": "json_object"}` enforces valid JSON
    - **Parameter-level**: `temperature=0.3` reduces randomness
    - **Code-level**: Regex fallback parsing handles edge cases

    ### 4. Iterative Versioning
    The prompt evolved from v1.0 (simple instruction) through v2.1 (structured JSON with
    multi-dimension scoring), each version addressing a specific limitation.

    ### Changelog
    | Version | Change | Issue Resolved |
    |---------|--------|---------------|
    | v1.0 | Simple instruction | Inconsistent output |
    | v1.1 | Role prompting | Generic responses |
    | v1.2 | Behavioral constraints | Still varied format |
    | v2.0 | Few-shot + JSON output | Unstable format |
    | v2.1 | Multi-dimension scores | Coarse scoring |
    """)


# ---------------------------------------------------------------------------
# Sample Data
# ---------------------------------------------------------------------------
SAMPLE_JD = """Position: AI Algorithm Intern

Responsibilities:
1. Participate in LLM fine-tuning and evaluation
2. Data processing and model training script development using Python
3. Research cutting-edge AI papers and write technical reports
4. Assist with model deployment and testing

Requirements:
1. MS/PhD candidate in CS, Math, Statistics or related fields (exceptional undergraduates also welcome)
2. Proficient in Python; familiar with PyTorch or TensorFlow
3. Understanding of Transformer, BERT, GPT foundations
4. Strong English technical reading ability
5. Minimum 4 days/week, 3+ months commitment

Bonus:
- NLP project experience
- Open source contributions on GitHub
- Kaggle or competition experience"""

SAMPLE_RESUME = """Name: Alex Chen
University: XYZ University — Computer Science, MS Candidate (Year 2)

Technical Skills:
- Languages: Python (advanced), C++ (basic), Java (basic)
- ML/DL: PyTorch, Hugging Face Transformers
- AI Foundations: Transformer, BERT, GPT architecture knowledge
- Tools: Git, Linux, Docker basics
- English: CET-6 540, comfortable reading technical papers

Experience:
1. BERT-based Sentiment Analysis System (Course Project)
   - Fine-tuned pre-trained BERT on IMDB dataset (92% accuracy)
   - Built Flask API for inference

2. Intelligent QA Assistant (Lab Project)
   - RAG system using LangChain + GPT API
   - ChromaDB as vector database
   - PDF document Q&A support

Competitions:
- Kaggle NLP入门 (Beginner NLP) — Top 20%

Reading:
- Papers: "Attention Is All You Need", "BERT: Pre-training of Deep Bidirectional Transformers"
"""
