from flask import Flask, render_template, request, jsonify, session
import requests
import json
import uuid
import re

app = Flask(__name__)
app.secret_key = "interview_coach_secret_2024"

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2"  # Change to your preferred model

ROLES = {
    "software_engineer": {
        "title": "Software Engineer",
        "icon": "💻",
        "description": "Algorithms, system design, coding concepts",
        "color": "#00d4ff"
    },
    "data_scientist": {
        "title": "Data Scientist",
        "icon": "📊",
        "description": "ML/AI, statistics, data analysis",
        "color": "#ff6b6b"
    },
    "product_manager": {
        "title": "Product Manager",
        "icon": "🎯",
        "description": "Strategy, roadmaps, stakeholder management",
        "color": "#ffd93d"
    },
    "devops_engineer": {
        "title": "DevOps Engineer",
        "icon": "⚙️",
        "description": "CI/CD, cloud infra, reliability",
        "color": "#6bcb77"
    },
    "frontend_developer": {
        "title": "Frontend Developer",
        "icon": "🎨",
        "description": "React, CSS, browser performance",
        "color": "#ff9f43"
    },
    "backend_developer": {
        "title": "Backend Developer",
        "icon": "🔧",
        "description": "APIs, databases, scalability",
        "color": "#a29bfe"
    }
}

INTERVIEWER_SYSTEM_PROMPT = """You are an expert technical interviewer conducting a professional job interview for the role of {role}.

Your behavior:
1. Ask ONE clear, specific interview question at a time
2. Questions should range from easy warm-ups to challenging deep-dives
3. After the candidate answers, provide:
   - A brief acknowledgment
   - Then ask the NEXT question
4. Keep a conversational, professional tone
5. Mix behavioral (STAR format) and technical questions
6. Track the conversation and don't repeat questions

Start with a warm greeting and your first question. Keep responses concise."""

EVALUATOR_SYSTEM_PROMPT = """You are an expert interview coach evaluating a candidate's answer for a {role} position.

Analyze this Q&A:
Question: {question}
Answer: {answer}

Provide evaluation in this EXACT JSON format (no markdown, pure JSON):
{{
  "score": <number 1-10>,
  "rating": "<Excellent|Good|Average|Needs Work>",
  "strengths": ["<strength1>", "<strength2>"],
  "improvements": ["<improvement1>", "<improvement2>"],
  "tip": "<one actionable tip>",
  "example_answer": "<brief example of a stronger answer>"
}}"""


def call_ollama(messages, system_prompt=None):
    """Call Ollama API with messages."""
    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "num_predict": 800
        }
    }
    if system_prompt:
        payload["system"] = system_prompt

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        return data["message"]["content"]
    except requests.exceptions.ConnectionError:
        return "ERROR: Cannot connect to Ollama. Please ensure Ollama is running on localhost:11434"
    except Exception as e:
        return f"ERROR: {str(e)}"


def evaluate_answer(role, question, answer):
    """Get structured evaluation from Ollama."""
    messages = [
        {
            "role": "user",
            "content": EVALUATOR_SYSTEM_PROMPT.format(
                role=role, question=question, answer=answer
            )
        }
    ]
    result = call_ollama(messages)

    # Try to extract JSON
    try:
        # Strip markdown if present
        clean = re.sub(r'```(?:json)?', '', result).strip()
        return json.loads(clean)
    except:
        return {
            "score": 5,
            "rating": "Average",
            "strengths": ["Answer provided"],
            "improvements": ["Could not parse detailed feedback"],
            "tip": "Be more specific and structured in your answer",
            "example_answer": "Provide context, explain your approach, and quantify results."
        }


@app.route("/")
def index():
    return render_template("index.html", roles=ROLES)


@app.route("/interview/<role_key>")
def interview(role_key):
    if role_key not in ROLES:
        return "Invalid role", 404
    role = ROLES[role_key]
    return render_template("interview.html", role=role, role_key=role_key)


@app.route("/api/start", methods=["POST"])
def start_interview():
    data = request.json
    role_key = data.get("role_key")

    if role_key not in ROLES:
        return jsonify({"error": "Invalid role"}), 400

    role = ROLES[role_key]
    session_id = str(uuid.uuid4())

    # Initialize conversation
    system = INTERVIEWER_SYSTEM_PROMPT.format(role=role["title"])
    messages = [{"role": "user", "content": "Start the interview."}]

    response = call_ollama(messages, system_prompt=system)

    return jsonify({
        "session_id": session_id,
        "message": response,
        "question_count": 1
    })


@app.route("/api/respond", methods=["POST"])
def respond():
    data = request.json
    role_key = data.get("role_key")
    history = data.get("history", [])
    user_answer = data.get("answer", "")
    question_count = data.get("question_count", 1)

    if role_key not in ROLES:
        return jsonify({"error": "Invalid role"}), 400

    role = ROLES[role_key]

    # Find the last question asked
    last_question = ""
    for msg in reversed(history):
        if msg["role"] == "assistant":
            last_question = msg["content"]
            break

    # Evaluate the answer
    evaluation = evaluate_answer(role["title"], last_question, user_answer)

    # Continue the interview
    system = INTERVIEWER_SYSTEM_PROMPT.format(role=role["title"])
    messages = history + [{"role": "user", "content": user_answer}]

    if question_count >= 5:
        messages.append({
            "role": "user",
            "content": "This was the last question. Please wrap up the interview with brief closing remarks."
        })
        next_message = call_ollama(messages, system_prompt=system)
        is_complete = True
    else:
        next_message = call_ollama(messages, system_prompt=system)
        is_complete = False

    return jsonify({
        "message": next_message,
        "evaluation": evaluation,
        "is_complete": is_complete,
        "question_count": question_count + 1
    })


@app.route("/api/check-ollama")
def check_ollama():
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=5)
        models = r.json().get("models", [])
        model_names = [m["name"] for m in models]
        return jsonify({"status": "ok", "models": model_names})
    except:
        return jsonify({"status": "error", "message": "Ollama not running"})


if __name__ == "__main__":
    print("🎙️  AI Interview Coach starting...")
    print("📡  Make sure Ollama is running: ollama serve")
    print(f"🤖  Using model: {OLLAMA_MODEL}")
    print("🌐  Open: http://localhost:5000")
    app.run(debug=True, port=5000)
