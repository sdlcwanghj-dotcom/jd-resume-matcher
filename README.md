<div align="center">

# 🎯 JD-Resume Matcher

**AI-powered Job Description & Resume Matching Analysis**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-FF4B4B)](https://streamlit.io/)
[![OpenAI](https://img.shields.io/badge/OpenAI-Compatible-412991)](https://openai.com/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](https://github.com/yourname/jd-resume-matcher/pulls)

<p align="center">
  <img src="https://img.shields.io/badge/Techniques-Role%20Prompting%20%7C%20Few--shot%20%7C%20Structured%20Output%20%7C%20Versioning-informational" alt="Techniques"/>
</p>

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Prompt Engineering Techniques](#-prompt-engineering-techniques)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Usage Guide](#-usage-guide)
- [Development](#-development)
- [Docker Deployment](#-docker-deployment)
- [Testing](#-testing)
- [Roadmap](#-roadmap)
- [License](#-license)

---

## 🎯 Overview

**JD-Resume Matcher** is an interactive web application that uses Large Language Models (LLMs) to analyze how well a candidate's resume matches a job description. It provides structured, multi-dimensional scoring and actionable feedback, demonstrating practical **Prompt Engineering** techniques.

Built for:
- **Job seekers** — Optimize your resume for specific roles
- **Recruiters** — Quick initial screening
- **AI/ML learners** — Study prompt engineering in a real application

---

## ✨ Features

### Core Analysis
| Feature | Description |
|---------|-------------|
| **Multi-dimensional Scoring** | Overall match + technical stack, project experience, soft skills |
| **Strengths Analysis** | Identifies specific areas where the candidate aligns with requirements |
| **Weaknesses Detection** | Pinpoints gaps and mismatches with the job description |
| **Actionable Suggestions** | Provides concrete improvement recommendations |
| **Summary** | Concise overall assessment (50 chars or less) |

### Technical Highlights
- **Structured JSON Output** — `response_format={"type": "json_object"}` + prompt-level schema
- **Few-shot Learning** — 2 cross-domain examples injected into the prompt
- **Role Prompting** — Recruitment expert persona with behavioral constraints
- **Fallback Parsing** — Regex-based JSON extraction handles edge cases
- **Session History** — Tracks recent analysis scores
- **One-click Sample Data** — Instant demo experience
- **Docker Support** — One-command deployment

---

## 🧠 Prompt Engineering Techniques

This project is designed as a **learning tool** for prompt engineering. Four key techniques are demonstrated:

### 1. Role Prompting
The model is assigned a **senior recruitment expert** persona with explicit behavioral constraints, ensuring professional, objective, and actionable analysis.

### 2. Few-shot Learning
Two complete analysis examples (backend and frontend roles) are injected before the real query, teaching the model the expected structure, tone, and analysis dimensions.

### 3. Structured Output
- **Prompt-level**: JSON schema template in the user message
- **API-level**: `response_format={"type": "json_object"}` enforces valid JSON
- **Parameter-level**: `temperature=0.3` reduces randomness
- **Code-level**: Regex fallback for edge cases

### 4. Iterative Versioning
The prompt evolved through 5 versions (v1.0 → v2.1), each addressing a specific limitation:

```
v1.0  Simple instruction          →  Inconsistent output
v1.1  + Role prompting            →  Generic responses
v1.2  + Behavioral constraints    →  Still varied format
v2.0  + Few-shot + JSON output    →  Stable format achieved
v2.1  + Multi-dimension scores    →  Fine-grained analysis
```

---

## 📁 Project Structure

```
jd-resume-matcher/
├── src/
│   ├── __init__.py          # Package init
│   ├── app.py               # Streamlit UI (main entry point)
│   ├── prompt_engine.py     # Prompt templates & message builder
│   ├── llm_client.py        # OpenAI API client with error handling
│   └── models.py            # Pydantic data models
├── tests/
│   ├── __init__.py
│   ├── test_prompt_engine.py    # Tests for prompt building
│   └── test_llm_client.py      # Tests for response parsing
├── .env.example             # Environment config template
├── .gitignore               # Git ignore rules
├── Dockerfile               # Container definition
├── docker-compose.yml       # Multi-service orchestration
├── pyproject.toml           # Project metadata & dev dependencies
├── requirements.txt         # Python dependencies
└── README.md                # You are here
```

### Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│  Streamlit  │────▶│  prompt_engine   │────▶│  LLM Client │
│  (src/app)  │     │  builds messages │     │  calls API  │
└──────┬──────┘     └──────────────────┘     └──────┬──────┘
       │                                            │
       │     ┌──────────────────┐                   │
       └────▶│   models.py      │◀──────────────────┘
             │  Pydantic models │
             └──────────────────┘
```

**Data Flow:**
1. User inputs JD + Resume in Streamlit UI
2. `prompt_engine.build_analysis_messages()` assembles the prompt (role + few-shot + format)
3. `LLMClient.analyze()` sends to OpenAI API with `response_format` enforcement
4. Response parsed into `MatchResult` Pydantic model
5. Streamlit renders structured results (scores, strengths, weaknesses, suggestions)

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- OpenAI-compatible API key (OpenAI, DeepSeek, etc.)

### Local Setup

```bash
# 1. Clone the repository
git clone https://github.com/yourname/jd-resume-matcher.git
cd jd-resume-matcher

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure your API key
cp .env.example .env
# Edit .env with your API key

# 4. Run the application
streamlit run src/app.py
```

Open **http://localhost:8501** in your browser.

### Docker Deployment

```bash
docker-compose up --build
```

Open **http://localhost:8501** in your browser.

---

## 📖 Usage Guide

### 1. Configure API
Enter your API key and model in the sidebar.

### 2. Input Data
Paste the job description and resume text, or click **"Load Sample Data"** for a demonstration.

### 3. Analyze
Click **"Analyze Match"** and wait ~5-10 seconds for the AI analysis.

### 4. Review Results
The analysis provides:
- **Overall Match Score** (0-100) with color coding
- **Dimension Scores** (Technical Stack, Project Experience, Soft Skills)
- **Strengths** — What the candidate does well
- **Weaknesses** — Specific gaps and mismatches
- **Suggestions** — Actionable improvement steps
- **Summary** — Concise overall assessment

### Supported LLM Providers

| Provider | Base URL |
|----------|----------|
| OpenAI | `https://api.openai.com/v1` |
| DeepSeek | `https://api.deepseek.com/v1` |
| Zhipu AI (GLM) | `https://open.bigmodel.cn/api/paas/v4` |
| Any OpenAI-compatible API | Your custom endpoint |

---

## 🛠 Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=term-missing

# Run specific test file
pytest tests/test_prompt_engine.py -v
```

### Code Style

```bash
# Install dev dependencies
pip install -e ".[dev]"
```

---

## 🐳 Docker Deployment

### Build & Run

```bash
docker-compose up --build -d
```

### View Logs

```bash
docker-compose logs -f
```

### Stop

```bash
docker-compose down
```

---

## 🗺 Roadmap

- [ ] **Multi-language support** — Auto-detect input language, switch few-shot examples
- [ ] **PDF Resume Upload** — Parse PDF resumes directly
- [ ] **Export Results** — Download analysis as PDF or JSON
- [ ] **Batch Analysis** — Compare multiple resumes against one JD
- [ ] **Custom Prompt Templates** — User-editable prompt configurations
- [ ] **Analysis History** — Persistent storage with SQLite

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ for learning Prompt Engineering**

⭐ Star this repo if you find it useful! ⭐

</div>
