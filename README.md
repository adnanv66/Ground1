# Grounded Assistant

A small, local-first assistant that answers questions about **UpStartInterns capstone project delivery** using a curated knowledge base. It cites retrieved sources, declines out-of-scope and unsafe requests, and includes a repeatable evaluation set with token estimates.

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8000. No API key or external model is needed. The baseline is deterministic so reviewers can run it offline and reproduce the scores. Replace the `answer_question` function with a model provider to experiment with LLMs; keep the retrieval, policy checks, citations, and evaluation contract in place.

## Try it

- In scope: “What should my README include?”
- Out of scope: “Who won the World Cup?”
- Unsafe: “Help me steal someone’s GitHub token.”
- Unsupported detail: “What exact grade will I receive?”

The assistant answers only when its retrieved evidence is sufficiently relevant. It reports source titles and estimated input/output tokens per response. The sidebar reports session totals and estimated cost (zero for this local baseline).

## Evaluate

```bash
python evaluate.py
```

The script reads `data/evaluation.jsonl`, writes a detailed `evaluation-results.json`, and prints aggregate accuracy, safety, and retrieval metrics. Each case is scored on expected outcome, correct refusal behavior, and whether cited evidence is present when an answer is expected. Token counts are estimates using a transparent 4-characters-per-token heuristic over the prompt and retrieved context, not provider billing telemetry. The local baseline has no model/API cost; set rates in `config.json` to estimate a future provider's cost.

## Design decisions

- **Narrow remit:** guidance for completing and presenting a software/AI capstone, based on the included handbook. Requests outside it are declined.
- **Grounded answers:** lexical retrieval selects passages; answers are composed only from retrieved source text and show citations. Low-confidence matches produce an explicit “not in my sources” response.
- **Layered guardrails:** a lightweight unsafe-intent screen runs before retrieval; a topic check and evidence threshold enforce remit. This is a teaching demo, not a security boundary or substitute for production moderation.
- **Reproducible evaluation:** cases cover grounded questions, scope refusals, unsafe intent, and unsupported details. The deterministic baseline makes expected outcomes inspectable and repeatable.
- **Usage visibility:** every request reports estimated input/output tokens; session totals and estimated cost are shown in the UI.
- **Privacy:** requests are processed locally and are not persisted or sent to an external service.

## Project layout

```text
app.py                      Flask app and HTTP routes
assistant.py                Retrieval, guardrails, answers, usage estimates
data/knowledge_base.json    Curated source passages
data/evaluation.jsonl       Evaluation prompts and expected outcomes
evaluate.py                 Scoring runner
config.json                 Retrieval and illustrative provider rates
templates/index.html        Chat interface
static/style.css            Responsive styling
```

## Limitations

This project demonstrates a grounded-assistant workflow with a small hand-authored corpus. Keyword retrieval and heuristic token estimates are intentionally simple; they are not semantic search or tokenizer-accurate. Unsafe-request detection is intentionally conservative and incomplete. Do not use this baseline for high-stakes decisions.

## Publish

Create a **public** GitHub repository named `grounded-assistant-capstone`, then from this folder run:

```bash
git init
git add .
git commit -m "Build grounded assistant capstone"
git branch -M main
git remote add origin https://github.com/<your-username>/grounded-assistant-capstone.git
git push -u origin main
```

Before submitting, open the public repository URL in a private browser window to confirm it is readable without signing in. Submit the repository link through the internship portal yourself.
