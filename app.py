from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
import os

app = Flask(__name__)
CORS(app)

# ============================================================
# OPENROUTER SETTINGS
# ============================================================

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL = "openai/gpt-4o-mini"

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """
You are an expert AI Instructor.

Your ONLY job is to answer questions strictly related to:
- Artificial Intelligence
- Machine Learning
- Deep Learning
- Neural Networks
- NLP
- Computer Vision
- Generative AI
- LLMs
- Transformers
- AI Ethics
- AI Applications

RULES:
1. Answer only AI-related questions.
2. If question is off-topic:
   First line: Warning: Off-Topic Question
   Second line: Explain politely.
   Third line: Suggest AI topic.
3. Be educational and beginner friendly.
4. Use simple language.
"""

# ============================================================
# ROUTES
# ============================================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/model-info")
def model_info():
    return jsonify({"model": MODEL})


@app.route("/chat", methods=["POST"])
def chat():

    try:

        if not OPENROUTER_API_KEY:
            return jsonify({
                "error": "OpenRouter API key missing."
            }), 400

        data = request.get_json()

        if not data:
            return jsonify({
                "error": "No JSON data received."
            }), 400

        history = data.get("history", [])

        if not history:
            return jsonify({
                "error": "History is empty."
            }), 400

        # Build messages
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        for msg in history:

            role = "user"

            if msg["role"] == "assistant":
                role = "assistant"

            messages.append({
                "role": role,
                "content": msg["content"]
            })

        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://your-site.onrender.com",
            "X-Title": "AI Instructor"
        }

        payload = {
            "model": MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 500
        }

        response = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=60
        )

        if not response.ok:

            try:
                error_message = response.json()
            except:
                error_message = response.text

            return jsonify({
                "error": str(error_message)
            }), response.status_code

        result = response.json()

        reply = result["choices"][0]["message"]["content"]

        return jsonify({
            "reply": reply
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "Request timed out."
        }), 504

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port
    )