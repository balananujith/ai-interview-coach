# 🎙️ AI Interview Coach

A local, private AI-powered interview practice tool built with **Flask + Ollama**.

## Features
- 🤖 Intelligent AI interviewer agents per role
- 📋 Real-time answer evaluation with scores (1–10)
- 💡 Actionable feedback: strengths, improvements & coach tips
- 📊 Session summary with average score
- 🔒 100% local — no data leaves your machine
- 6 interview roles: SWE, Data Scientist, PM, DevOps, Frontend, Backend

---

## Setup

### 1. Install Ollama
```bash
# macOS / Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Pull a model (choose one)
ollama pull llama3.2        # Recommended (fast, 2GB)
ollama pull mistral         # Alternative
ollama pull llama3.1:8b     # Larger, better quality
```

### 2. Start Ollama
```bash
ollama serve
```

### 3. Install Python dependencies
```bash
cd ai-interview-coach
pip install -r requirements.txt
```

### 4. (Optional) Change the model
Edit `app.py` line 10:
```python
OLLAMA_MODEL = "llama3.2"  # Change to your model
```

### 5. Run the app
```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## Project Structure
```
ai-interview-coach/
├── app.py              # Flask backend + Ollama integration
├── requirements.txt
└── templates/
    ├── index.html      # Landing page with role selection
    └── interview.html  # Interview chat + live evaluation UI
```

## How it works
1. Select an interview role from the landing page
2. The AI agent greets you and asks questions (5 total)
3. Type your answer and submit
4. A second AI agent evaluates your answer in real-time
5. See your score, strengths, and improvements after each answer
6. Get a final summary score at the end
