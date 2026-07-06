# 🤖📄 AI Resume Analyzer

A privacy-first resume analyzer that runs **entirely on your local machine**
using [Ollama](https://ollama.com) and Google's **Gemma** model — no data
ever leaves your computer, no API keys, no cost per analysis.

Upload a PDF resume and get:

- ✅ A concise summary of the candidate's profile
- ✅ Key skills extracted automatically
- ✅ Strengths and areas to improve
- ✅ Before/after rewrites of weak bullet points
- ✅ Career recommendations tailored to a target role
- ✅ A quick 0–100 quality + ATS-friendliness score

## 🖥️ Demo

<p align="center">
  <img src="assets/images/demo.png" width="900">
</p>

## 🏗️ Architecture

```
resume-analyzer/
├── app.py          # Streamlit UI
├── pdf_reader.py   # PDF text extraction (pdfplumber + PyPDF2 fallback)
├── analyzer.py      # Ollama API integration (Gemma model)
├── prompts.py       # Prompt templates
└── requirements.txt
```

## 🚀 Getting Started

### 1. Install Ollama and pull a Gemma model

```bash
# Install Ollama: https://ollama.com/download
ollama pull gemma2:9b      # or gemma2:2b for a lighter/faster model
ollama serve                # starts the local API on :11434
```

### 2. Install Python dependencies

```bash
git clone https://github.com/<your-username>/resume-analyzer.git
cd resume-analyzer
pip install -r requirements.txt
```

### 3. Run the app

```bash
streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

## ⚙️ Configuration

- Change the default model in `analyzer.py` (`DEFAULT_MODEL`), or pick one
  live from the sidebar dropdown (auto-populated from `ollama list`).
- Tune the prompt wording in `prompts.py` without touching any app logic.

## 🛣️ Roadmap

- [ ] Multi-resume batch comparison
- [ ] Export analysis as PDF
- [ ] Resume-vs-job-description match scoring
- [ ] Support for DOCX uploads

## 📄 License

MIT — free to use, modify, and share.

---

Built with [Streamlit](https://streamlit.io) + [Ollama](https://ollama.com) + Gemma.