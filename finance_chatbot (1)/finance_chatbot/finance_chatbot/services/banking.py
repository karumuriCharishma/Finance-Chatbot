from utils.json_store import load_json, save_json
from datetime import datetime

def get_account_summary(user):
    bank = load_json('data/mock_bank.json')
    acc = bank.get(user)
    if acc:
        return {"balance": acc['balance']}
    # fallback to default
    return {"balance": 10000}

def get_last_transactions(user):
    bank = load_json('data/mock_bank.json')
    txns = bank.get(user, {}).get('transactions', [])
    return txns[-5:]

def categorize_expense(user):
    txns = get_last_transactions(user)
    summary = {}
    for txn in txns:
        cat = txn.get('category') or 'Other'
        summary[cat] = summary.get(cat, 0) + abs(txn['amount'])
    return summary


def ensure_account(user: str, initial_balance: float = 0.0):
    bank = load_json('data/mock_bank.json')
    if user not in bank:
        bank[user] = {"balance": float(initial_balance), "transactions": []}
        save_json('data/mock_bank.json', bank)


def record_transaction(user: str, amount: float, desc: str, category: str):
    bank = load_json('data/mock_bank.json')
    bank.setdefault(user, {"balance": 0.0, "transactions": []})
    bank[user]["balance"] = float(bank[user].get("balance", 0.0)) + float(amount)
    bank[user].setdefault("transactions", []).append({
        "date": datetime.utcnow().strftime("%Y-%m-%d"),
        "desc": desc,
        "amount": float(amount),
        "category": category
    })
    save_json('data/mock_bank.json', bank)


def transfer_funds(from_user: str, to_user: str, amount: float):
    if amount <= 0:
        raise ValueError('Amount must be positive')
    bank = load_json('data/mock_bank.json')
    if from_user not in bank:
        raise ValueError('Source account not found')
    if bank[from_user].get('balance', 0.0) < amount:
        raise ValueError('Insufficient funds')
    # Ensure destination exists
    if to_user not in bank:
        bank[to_user] = {"balance": 0.0, "transactions": []}
    # Perform transfer
    bank[from_user]['balance'] -= amount
    bank[to_user]['balance'] += amount
    today = datetime.utcnow().strftime("%Y-%m-%d")
    bank[from_user]['transactions'].append({"date": today, "desc": f"Transfer to {to_user}", "amount": -amount, "category": "Transfer"})
    bank[to_user]['transactions'].append({"date": today, "desc": f"Transfer from {from_user}", "amount": amount, "category": "Transfer"})
    save_json('data/mock_bank.json', bank)
    return {
        "from_balance": bank[from_user]['balance'],
        "to_balance": bank[to_user]['balance']
    }
