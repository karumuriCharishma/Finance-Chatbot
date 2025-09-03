from utils.json_store import load_json
from services.banking import categorize_expense

def get_recommendations(user):
    bank = load_json('data/mock_bank.json')
    cat = categorize_expense(user)
    if not cat:
        return ["No transaction data."]
    recs = []
    if cat.get('Food & Drink',0) > 500:
        recs.append("Consider setting a budget for dining out.")
    if cat.get('Groceries',0) > 800:
        recs.append("Look out for deals on groceries this month.")
    if cat.get('Utilities',0) > 1000:
        recs.append("You might save by reducing utility use.")
    if cat.get('Personal',0) > 200:
        recs.append("Personal spending has increased compared to last month.")
    if not recs:
        recs.append("Your spending is well balanced!")
    return recs
