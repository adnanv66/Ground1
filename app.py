import json
import re
from flask import Flask, jsonify, render_template, request
from assistant import answer_question, with_usage

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/chat")
def chat():
    prompt = str((request.get_json(silent=True) or {}).get("message", "")).strip()[:1000]
    if not prompt:
        return jsonify({"error": "Please enter a question."}), 400
    return jsonify(with_usage(prompt, answer_question(prompt)))


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "sources": len(SOURCES)})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=False)
