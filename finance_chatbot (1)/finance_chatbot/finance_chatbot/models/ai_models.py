import os
import requests

import ollama

from config import Config


def _configure_ollama_host_if_set() -> None:
    if getattr(Config, 'OLLAMA_HOST', None):
        os.environ['OLLAMA_HOST'] = Config.OLLAMA_HOST


def _ask_gemini(model_endpoint: str, prompt: str) -> str:
    api_key = getattr(Config, 'GEMINI_API_KEY', None)
    if not api_key:
        return 'Gemini API key not configured.'
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_endpoint}:generateContent"
    last_err = None
    for attempt in range(2):
        try:
            resp = requests.post(url, params={'key': api_key}, json={
                'contents': [{'parts': [{'text': prompt}]}]
            }, timeout=45)
            data = resp.json()
            text = data.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', '')
            if text:
                return text
            last_err = 'No response.'
        except Exception as e:
            last_err = f'Gemini Error: {str(e)}'
    return last_err or 'No response.'


def _wrap_structured(prompt: str, eli5: bool) -> str:
    p_lower = (prompt or '').strip().lower()
    greetings = ['hi', 'hello', 'hey', 'yo', 'sup']
    if len(p_lower) <= 12 and any(p_lower.startswith(g) for g in greetings):
        # Keep greetings natural and relevant
        return (
            "You are a friendly finance assistant. Reply with a short, warm greeting and one question "
            "asking how you can help with finance (investing, saving, budgeting, tax, currency)."
        )

    fmt = (
        "You are a finance assistant. Do NOT output placeholders or templates like meeting minutes. "
        "Only include factual, finance-relevant content based on the prompt.\n"
        "Format your response in Markdown with these sections exactly:\n"
        "## Summary\n"
        "## Key Points\n- Use bullet list\n"
        "## Action Steps\n- Provide a numbered checklist\n"
        "## Caveats\n- Note assumptions and risks briefly\n"
    )
    if eli5:
        prompt = f"Explain for a beginner: {prompt}"
    return f"{prompt}\n\n{fmt}"


def ask_ai(model_name, prompt, eli5=False):
    prompt_full = _wrap_structured(prompt, eli5)
    try:
        if model_name == 'Granite 3.1 MoE 1B':
            _configure_ollama_host_if_set()
            response = ollama.chat(
                model='granite3.1-moe:1b',
                messages=[{"role": "user", "content": prompt_full}],
                stream=False,
            )
            return (response or {}).get('message', {}).get('content', 'No response from Granite.')
        elif model_name == 'Gemini 2.5 Flash':
            text = _ask_gemini('gemini-2.5-flash', prompt_full)
            if ('Gemini API key not configured' in text) or text.startswith('Gemini Error'):
                # Fallback to Granite if Gemini key missing
                _configure_ollama_host_if_set()
                response = ollama.chat(
                    model='granite3.1-moe:1b',
                    messages=[{"role": "user", "content": prompt_full}],
                    stream=False,
                )
                return (response or {}).get('message', {}).get('content', 'No response from Granite.')
            return text
        elif model_name == 'Gemini 2.0 Flash':
            # Deprecated path kept for compatibility; route to 2.5 Flash
            text = _ask_gemini('gemini-2.5-flash', prompt_full)
            if ('Gemini API key not configured' in text) or text.startswith('Gemini Error'):
                _configure_ollama_host_if_set()
                response = ollama.chat(
                    model='granite3.1-moe:1b',
                    messages=[{"role": "user", "content": prompt_full}],
                    stream=False,
                )
                return (response or {}).get('message', {}).get('content', 'No response from Granite.')
            return text
        else:
            return 'Unsupported model.'
    except Exception as e:
        return f"AI Error: {str(e)}"


def compare_ai(prompt, eli5=False):
    # Comparison simplified to Granite only
    return {'Granite 3.1 MoE 1B': ask_ai('Granite 3.1 MoE 1B', prompt, eli5)}


def available_models():
    # Chatbot uses only Granite; AI tools may internally call Gemini
    return ['Granite 3.1 MoE 1B']
