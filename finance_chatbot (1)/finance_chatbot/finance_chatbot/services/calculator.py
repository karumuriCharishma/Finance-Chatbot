from utils.charts import save_emi_chart, save_sip_chart, save_retirement_chart

def calculate_emi(principal, rate, tenure, user):
    monthly_r = rate/(12*100)
    tenure_months = tenure*12
    emi = (principal * monthly_r * ((1+monthly_r)**tenure_months)) / (((1+monthly_r)**tenure_months)-1)
    total_payment = emi * tenure_months
    interest = total_payment - principal
    chart_file = save_emi_chart(principal, rate, tenure, emi, user)
    return {"emi": round(emi,2), "total_payment": round(total_payment,2), "interest": round(interest,2)}, chart_file

def calculate_sip(monthly, rate, years, user):
    monthly_r = rate/(12*100)
    n = years*12
    future = monthly * (((1+monthly_r)**n -1)/monthly_r) * (1+monthly_r)
    invested = monthly * n
    chart_file = save_sip_chart(monthly, rate, years, user)
    return {"future_value": round(future,2), "invested": round(invested,2), "gain": round(future-invested,2)}, chart_file

def calculate_retirement(monthly, rate, years, user):
    return calculate_sip(monthly, rate, years, user)


def calculate_tax(annual_income: float, deductions: float = 0.0, expenses: float = 0.0):
    taxable = max(0.0, annual_income - deductions)
    bands = [
        (250000, 0.0),
        (250000, 0.05),
        (500000, 0.20),
        (float('inf'), 0.30)
    ]
    remaining = taxable
    tax = 0.0
    slabs = []
    for limit, rate in bands:
        portion = min(remaining, limit)
        if portion > 0:
            t = portion * rate
            tax += t
            slabs.append({'amount': portion, 'rate': rate, 'tax': t})
            remaining -= portion
        if remaining <= 0:
            break
    effective_rate = (tax / annual_income) if annual_income > 0 else 0.0
    return {
        'annual_income': annual_income,
        'deductions': deductions,
        'taxable_income': taxable,
        'tax': round(tax, 2),
        'effective_rate': round(effective_rate * 100, 2),
        'slabs': slabs
    }