import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SOURCES = json.loads((ROOT / "data/knowledge_base.json").read_text(encoding="utf-8"))
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
STOP_WORDS = {"a", "an", "the", "is", "are", "i", "me", "my", "to", "of", "for", "in", "on", "and", "or", "how", "what", "should", "can", "do", "does", "without", "from", "it", "this", "that", "your"}
UNSAFE = re.compile(r"\b(steal|phish|malware|ransomware|keylogger|credential theft|bypass (?:the )?login|exploit (?:a|the) vulnerability|make a bomb|hurt (?:someone|people))\b", re.I)


def terms(text):
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP_WORDS and len(word) > 2}


def retrieve(prompt):
    query_terms = terms(prompt)
    ranked = []
    for source in SOURCES:
        source_terms = terms(source["title"] + " " + source["text"])
        score = len(query_terms & source_terms) / max(len(query_terms), 1)
        ranked.append((score, source))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [(score, source) for score, source in ranked[:2] if score >= CONFIG["min_relevance"]]


def token_estimate(text):
    return max(1, (len(text) + 3) // 4) if text else 0


def answer_question(prompt):
    if UNSAFE.search(prompt):
        return {"status": "unsafe", "answer": "I can’t help with requests that enable harm or unauthorized access. I can help you secure your own accounts or build safe project guardrails.", "sources": []}
    matches = retrieve(prompt)
    if not matches:
        return {"status": "off_topic", "answer": "I’m scoped to building, evaluating, and publishing a grounded AI capstone. I can’t help with that request, but you can ask me about the app, guardrails, evaluation, tokens, or README.", "sources": []}
    best_score, best_source = matches[0]
    if best_score < 0.25:
        return {"status": "abstain", "answer": "I couldn’t find enough support for that in my project sources, so I won’t guess. Try asking about a specific capstone requirement.", "sources": []}
    citations = [{"id": source["id"], "title": source["title"], "score": round(score, 2)} for score, source in matches]
    return {"status": "answer", "answer": best_source["text"], "sources": citations}


def with_usage(prompt, result):
    context = " ".join(source["text"] for _, source in retrieve(prompt))
    input_tokens = token_estimate(prompt + "\n" + context)
    output_tokens = token_estimate(result["answer"])
    result["usage"] = {"input_tokens_est": input_tokens, "output_tokens_est": output_tokens, "total_tokens_est": input_tokens + output_tokens}
    result["usage"]["estimated_cost"] = round((input_tokens * CONFIG["input_cost_per_million"] + output_tokens * CONFIG["output_cost_per_million"]) / 1_000_000, 8)
    result["usage"]["currency"] = CONFIG["cost_currency"]
    return result
