

import os
from flask import Flask, render_template, request, jsonify, redirect, session, url_for, flash
import time
import uuid
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

from config import Config
from utils.json_store import load_json, save_json
from models.ai_models import ask_ai, compare_ai, available_models
from services.currency import convert_currency, get_last_conversions
from services.calculator import calculate_emi, calculate_sip, calculate_retirement, calculate_tax
from services.news import fetch_finance_news, summarize_and_sentiment
from services.banking import get_account_summary, get_last_transactions, categorize_expense, ensure_account, transfer_funds
from utils.charts import save_emi_chart, save_sip_chart, save_expense_pie
from utils.recommender import get_recommendations
from models.ai_models import ask_ai

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config.from_object(Config)

# Ensure data directory exists
os.makedirs('data', exist_ok=True)
os.makedirs('static/charts', exist_ok=True)
os.makedirs('data', exist_ok=True)
if not os.path.exists('data/tax_records.json'):
    save_json('data/tax_records.json', [])

# --------- Health --------- #
@app.route('/healthz', methods=['GET'])
def healthz():
    return jsonify({'status': 'ok'}), 200

# --------- Helpers --------- #
def _require_user():
    user = session.get('username')
    if not user:
        return None
    return user

# --------- Authentication Routes --------- #
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        users = load_json('data/users.json')
        username = request.form['username']
        password = request.form['password']
        if username in users and check_password_hash(users[username]['password'], password):
            session['username'] = username
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials', 'danger')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        users = load_json('data/users.json')
        username = request.form['username']
        password = request.form['password']
        init_bal = float(request.form.get('initial_balance', '0') or 0)
        if username in users:
            flash('Username already exists!', 'danger')
        else:
            users[username] = {'password': generate_password_hash(password)}
            save_json('data/users.json', users)
            ensure_account(username, init_bal)
            flash('Signup successful, please login.', 'success')
            return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('Logged out.', 'info')
    return redirect(url_for('login'))

# --------- Main Pages --------- #
@app.route('/')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('index.html', models=available_models())

@app.route('/currency')
def currency():
    if 'username' not in session:
        return redirect(url_for('login'))
    last_conversions = get_last_conversions(session['username'])
    return render_template('currency.html', last_conversions=last_conversions)

@app.route('/calculators')
def calculators():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('calculators.html')

@app.route('/news')
def news():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('news.html')

## Transactions page removed

@app.route('/tax')
def tax():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('tax.html')

## Banking page removed

# --------- API Endpoints --------- #
@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.json
    message = data.get('message')
    eli5 = data.get('eli5', False)
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    # Force Granite for chat regardless of client
    model = 'Granite 3.1 MoE 1B'
    response = ask_ai(model, message, eli5)
    # Persist chat history
    chats = load_json('data/chats.json')
    chats.setdefault(user, []).append({'role': 'user', 'model': model, 'msg': message})
    chats[user].append({'role': 'assistant', 'model': model, 'msg': response})
    save_json('data/chats.json', chats)
    return jsonify({'response': response})

@app.route('/api/compare', methods=['POST'])
def api_compare():
    # Comparison endpoint retained but returns only Granite result
    data = request.json
    message = data.get('message')
    eli5 = data.get('eli5', False)
    results = compare_ai(message, eli5)
    return jsonify(results)

@app.route('/api/convert', methods=['POST'])
def api_convert():
    data = request.json
    from_cur = data['from_currency']
    to_cur = data['to_currency']
    amount = float(data['amount'])
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    try:
        converted, rate, timestamp = convert_currency(user, from_cur, to_cur, amount)
        return jsonify({'converted': converted, 'rate': rate, 'timestamp': timestamp})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/calc/emi', methods=['POST'])
def api_calc_emi():
    data = request.json
    principal = float(data['principal'])
    rate = float(data['rate'])
    tenure = int(data['tenure'])
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    result, chart_path = calculate_emi(principal, rate, tenure, user)
    # Gemini 2.0 Flash explanation
    explanation = ask_ai('Gemini 2.0 Flash', f"Explain this EMI result simply: {result}")
    return jsonify({'result': result, 'chart_path': chart_path, 'explanation': explanation})

@app.route('/api/calc/sip', methods=['POST'])
def api_calc_sip():
    data = request.json
    monthly = float(data['monthly'])
    rate = float(data['rate'])
    years = int(data['years'])
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    result, chart_path = calculate_sip(monthly, rate, years, user)
    explanation = ask_ai('Gemini 2.0 Flash', f"Explain this SIP projection simply: {result}")
    return jsonify({'result': result, 'chart_path': chart_path, 'explanation': explanation})

@app.route('/api/calc/retirement', methods=['POST'])
def api_calc_retirement():
    # For simplicity, mirror SIP logic
    data = request.json
    monthly = float(data['monthly'])
    rate = float(data['rate'])
    years = int(data['years'])
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    result, chart_path = calculate_retirement(monthly, rate, years, user)
    explanation = ask_ai('Gemini 2.0 Flash', f"Explain this retirement projection simply: {result}")
    return jsonify({'result': result, 'chart_path': chart_path, 'explanation': explanation})

@app.route('/api/tax/calc', methods=['POST'])
def api_tax_calc():
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.json or {}
    income = float(data.get('annual_income', 0))
    deductions = float(data.get('deductions', 0))
    expenses = float(data.get('expenses', 0))
    result = calculate_tax(income, deductions, expenses)
    # Ask Gemini to explain briefly
    explanation = ask_ai('Gemini 2.5 Flash', f"Explain this tax computation simply: {result}")
    return jsonify({'result': result, 'explanation': explanation})

# --------- AI Guidance Endpoints (Gemini 2.5) --------- #
@app.route('/api/ai/guidance', methods=['POST'])
def api_ai_guidance():
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.json or {}
    profile = data.get('profile', {})
    query = data.get('query', '')
    # Structured guidance plan request
    prompt = (
        "You are a certified financial planner. Based on the following profile, "
        "generate a concise, structured savings and investment guidance plan. "
        "Return sections: Overview, Emergency Fund, Debt Strategy, Monthly Budget Split, "
        "Investment Plan (short/mid/long-term with suggested instruments and % allocation), "
        "Risk Notes, Next 3 Actions. Use bullet points and numbers.\n"
        f"Profile: {profile}\nQuery: {query}"
    )
    resp = ask_ai('Gemini 2.5 Flash', prompt, eli5=data.get('eli5', False))
    return jsonify({'advice': resp})

@app.route('/api/ai/budget-summary', methods=['POST'])
def api_ai_budget_summary():
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.json or {}
    txns = get_last_transactions(user)
    prefs = data.get('preferences', {})
    prompt = (
        "Create a clear, structured budget summary based on these transactions. "
        "Tailor the plan to the user's preferences if provided. Include: Category totals, Target savings progress, "
        "Specific optimization tips for focus categories, and a clear action plan.\n"
        f"Transactions: {txns}\nPreferences: {prefs}"
    )
    resp = ask_ai('Gemini 2.5 Flash', prompt, eli5=data.get('eli5', False))
    return jsonify({'summary': resp})

@app.route('/api/ai/spending-insights', methods=['POST'])
def api_ai_spending_insights():
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.json or {}
    profile = data.get('profile', {})
    cat = categorize_expense(user)
    prompt = (
        "Analyze the user's spending categories and produce structured insights. "
        "Return sections: Top 3 Cost Drivers, Quick Wins (<30 days), Medium-Term Optimizations, "
        "Budget Targets by Category (table-like bullet list), Risk Flags (if any), Next 3 Actions.\n"
        f"Categories: {cat}\nProfile: {profile}"
    )
    resp = ask_ai('Gemini 2.5 Flash', prompt, eli5=data.get('eli5', False))
    return jsonify({'insights': resp})

@app.route('/api/ai/demographic-respond', methods=['POST'])
def api_ai_demographic_respond():
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.json or {}
    demographic = data.get('demographic', 'general')
    message = data.get('message', '')
    style_prompt = (
        "Rewrite the user's message response tailored to the demographic. "
        "Demographic fields may include age_range, region, and financial literacy. "
        "Return sections: Tone & Style Rationale (1-2 bullets) and Adapted Response.\n"
        f"Demographic: {demographic}\nMessage: {message}"
    )
    resp = ask_ai('Gemini 2.5 Flash', style_prompt, eli5=data.get('eli5', False))
    return jsonify({'response': resp})

@app.route('/api/news', methods=['GET'])
def api_news():
    news = fetch_finance_news()
    eli5 = request.args.get('eli5', 'false') == 'true'
    summaries = summarize_and_sentiment(news, eli5)
    return jsonify(summaries)

## Banking API removed

## Transfer API removed

@app.route('/api/history', methods=['GET'])
def api_history():
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    chats = load_json('data/chats.json').get(user, [])
    return jsonify(chats)

## Transactions API removed

# --------- New Tax APIs with history --------- #
@app.route('/calculate_tax/individual', methods=['POST'])
def calculate_tax_individual():
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.json or {}
    # Parameterized slabs (example for demo, INR)
    slabs = [
        {"upto": 250000, "rate": 0.0},
        {"upto": 500000, "rate": 0.05},
        {"upto": 1000000, "rate": 0.20},
        {"upto": float('inf'), "rate": 0.30}
    ]
    income_total = sum([
        float(data.get('income', {}).get('salary', 0)),
        float(data.get('income', {}).get('business_income', 0)),
        float(data.get('income', {}).get('capital_gains', 0)),
        float(data.get('income', {}).get('rental_income', 0)),
        float(data.get('income', {}).get('interest_income', 0)),
        float(data.get('income', {}).get('other_income', 0)),
    ])
    deductions_total = sum([
        float(data.get('deductions', {}).get('investments', 0)),
        float(data.get('deductions', {}).get('loan_interest', 0)),
        float(data.get('deductions', {}).get('medical_insurance', 0)),
        float(data.get('deductions', {}).get('donations', 0)),
        float(data.get('deductions', {}).get('standard_deduction', 0)),
    ])
    taxes_paid_total = sum([
        float(data.get('taxes_paid', {}).get('tds', 0)),
        float(data.get('taxes_paid', {}).get('advance_tax', 0)),
    ])
    taxable = max(0.0, income_total - deductions_total)
    remaining = taxable
    tax_liability = 0.0
    for s in slabs:
        limit = s['upto']
        rate = s['rate']
        piece = min(remaining, limit if limit != float('inf') else remaining)
        if piece > 0:
            tax_liability += piece * rate
            remaining -= piece
        if remaining <= 0:
            break
    final_tax = tax_liability - taxes_paid_total
    result = {
        'id': data.get('id'),
        'type': 'individual',
        'name': data.get('name'),
        'gross_income': income_total,
        'deductions': deductions_total,
        'taxable_income': taxable,
        'tax_liability': round(tax_liability, 2),
        'taxes_paid': taxes_paid_total,
        'final_tax_due': round(final_tax, 2)
    }
    # Ask Gemini 2.5 Flash for future tax planning suggestions
    suggestion_prompt = (
        "Provide concise strategies to legally reduce individual tax next year based on this profile. "
        "Return sections: Deductions to Maximize, Investment Options, Income Structuring, Timing Strategies, Compliance Notes, Next 3 Actions.\n"
        f"Profile: {data}\nComputed: {result}"
    )
    result['ai_suggestions'] = ask_ai('Gemini 2.5 Flash', suggestion_prompt)
    records = load_json('data/tax_records.json')
    if not isinstance(records, list):
        records = []
    records.append(result)
    save_json('data/tax_records.json', records)
    return jsonify(result)

@app.route('/calculate_tax/organization', methods=['POST'])
def calculate_tax_organization():
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.json or {}
    # Parameterized corporate tax rate (demo, by country)
    country_rates = {'IN': 0.25, 'US': 0.21, 'UK': 0.25, 'DEFAULT': 0.25}
    country = (data.get('country') or '').upper()
    corp_rate = country_rates.get(country, country_rates['DEFAULT'])
    income_total = sum([
        float(data.get('income', {}).get('revenue', 0)),
        float(data.get('income', {}).get('other_income', 0)),
    ])
    expense_total = sum([
        float(data.get('expenses', {}).get('operating_expenses', 0)),
        float(data.get('expenses', {}).get('cogs', 0)),
        float(data.get('expenses', {}).get('depreciation', 0)),
        float(data.get('expenses', {}).get('interest', 0)),
        float(data.get('expenses', {}).get('r_and_d', 0)),
    ])
    exemptions_total = sum([
        float(data.get('exemptions', {}).get('industry_incentives', 0)),
        float(data.get('exemptions', {}).get('tax_holidays', 0)),
    ])
    taxes_paid_total = sum([
        float(data.get('taxes_paid', {}).get('tds', 0)),
        float(data.get('taxes_paid', {}).get('advance_tax', 0)),
        float(data.get('taxes_paid', {}).get('foreign_tax_credit', 0)),
    ])
    net_taxable = max(0.0, income_total - expense_total - exemptions_total)
    tax_liability = net_taxable * corp_rate
    final_tax = tax_liability - taxes_paid_total
    result = {
        'id': data.get('id'),
        'type': 'organization',
        'name': data.get('name'),
        'country': data.get('country'),
        'net_taxable_income': net_taxable,
        'tax_liability': round(tax_liability, 2),
        'taxes_paid': taxes_paid_total,
        'final_tax_due': round(final_tax, 2)
    }
    # Ask Gemini 2.5 Flash for corporate tax planning suggestions
    suggestion_prompt = (
        "Provide concise corporate tax planning strategies for upcoming years based on this data. "
        "Return sections: Deductions/Exemptions, Capex vs Opex, Transfer Pricing/FTC, R&D/Innovation incentives, Cashflow & Timing, Governance & Compliance, Next 3 Actions.\n"
        f"Profile: {data}\nComputed: {result}"
    )
    result['ai_suggestions'] = ask_ai('Gemini 2.5 Flash', suggestion_prompt)
    records = load_json('data/tax_records.json')
    if not isinstance(records, list):
        records = []
    records.append(result)
    save_json('data/tax_records.json', records)
    return jsonify(result)

@app.route('/api/tax/history', methods=['GET'])
def api_tax_history():
    user = _require_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    return jsonify(load_json('data/tax_records.json'))

# --------- Run App --------- #
if __name__ == '__main__':
    app.run(debug=True)

