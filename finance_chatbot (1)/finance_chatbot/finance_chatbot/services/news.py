import requests
from models.ai_models import ask_ai
from config import Config

def fetch_finance_news():
    # Prefer Financial Modeling Prep (has demo key) to ensure results
    api_key = getattr(Config, 'FMP_API_KEY', None) or 'demo'
    url = 'https://financialmodelingprep.com/api/v3/stock_news'
    try:
        resp = requests.get(url, params={'limit': 5, 'apikey': api_key}, timeout=15)
        if resp.status_code != 200:
            return []
        data = resp.json() or []
        # Normalize to gnews-like structure
        articles = []
        for item in data[:5]:
            articles.append({
                'title': item.get('title', ''),
                'url': item.get('url', ''),
                'description': item.get('text', ''),
            })
        return articles
    except Exception:
        return []

def _mock_articles():
    return [
        { 'title': 'Markets steady amid rate expectations', 'url': 'https://example.com/a', 'description': 'Equities were little changed as traders weigh central bank signals.' },
        { 'title': 'Oil edges higher on supply concerns', 'url': 'https://example.com/b', 'description': 'Crude prices rose modestly after reports of tighter output.' },
        { 'title': 'Tech stocks lead gains', 'url': 'https://example.com/c', 'description': 'Semiconductors rallied on strong guidance from major chipmakers.' },
    ]

def summarize_and_sentiment(articles, eli5=False):
    if not articles:
        articles = _mock_articles()
    summaries = []
    for art in articles:
        summary = ask_ai(
            "Gemini 2.5 Flash",
            f"{art['title']}\n{art.get('description','')}\nSummarize and rate sentiment.",
            eli5
        )
        if not summary or 'Gemini API key not configured' in summary:
            summary = art.get('description', 'No summary available.')
        summaries.append({
            "title": art['title'],
            "url": art['url'],
            "summary": summary
        })
    return summaries
