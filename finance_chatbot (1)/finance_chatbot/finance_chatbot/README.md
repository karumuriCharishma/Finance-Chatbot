# Finance Chatbot Web App

A production-ready, multi-page Flask web app: your personal finance AI assistant. Features chat, calculators, currency rates, news sentiment, and a mock bank dashboard. Data is stored in JSON files (no SQL required).

---

## Features

- **AI Finance Chatbot**: Gemini 2.5 Flash (chat, news, guidance). Gemini 2.0 Flash (calc explanations). IBM Granite 3.1 MoE 1B via Ollama (currency kept local).
- **Side-by-side Model Comparison** & ELI5 toggle.
- **Financial Calculators**: EMI, SIP, Retirement with charts.
- **Currency Converter**: Get real-time FX rates with history.
- **Finance News + Sentiment**: Live headlines, AI summary, sentiment, and ELI5 mode.
- **Banking Demo**: Mock account, categorized spending, and AI-powered recommendations.
- **Secure Auth**: Login/signup with password hashing.

---

## Setup Instructions

1. **Clone the repo**

2. **Install Ollama and Granite model**
   - Install Ollama: https://ollama.com/download
   - Pull the model: `ollama pull granite3.1-moe:1b`

3. **Environment**
   - Create `.env` in project root (optional):
     - `SECRET_KEY=replace_me`
     - `GEMINI_API_KEY=your_google_api_key`
     - `OLLAMA_HOST=http://localhost:11434`

4. **Python environment**
   - Windows PowerShell:
     - `python -m venv .venv`
     - `.\.venv\Scripts\python.exe -m pip install --upgrade pip`
     - `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`

5. **Run**
   - `.\.venv\Scripts\python.exe app.py`
   - Open http://127.0.0.1:5000/

6. **Health check**
   - GET `/healthz` should return `{ "status": "ok" }`

## New AI Endpoints (Gemini 2.5 Flash)
- `POST /api/ai/guidance` { profile, query, eli5? }
- `POST /api/ai/budget-summary` { eli5? }
- `POST /api/ai/spending-insights` { profile, eli5? }
- `POST /api/ai/demographic-respond` { demographic, message, eli5? }

