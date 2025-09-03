import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

def save_emi_chart(principal, rate, tenure, emi, user):
    months = list(range(1, tenure*12+1))
    balances = [principal - (emi*m) for m in months]
    img_path = f'static/charts/{user}_emi.png'
    plt.figure(figsize=(6,2.5))
    plt.plot(months, balances)
    plt.title('Loan Amortization')
    plt.xlabel('Month')
    plt.ylabel('Principal Remaining')
    plt.tight_layout()
    plt.savefig(img_path)
    plt.close()
    return img_path

def save_sip_chart(monthly, rate, years, user):
    vals = []
    balance = 0
    monthly_r = rate/1200
    for i in range(years*12):
        balance = (balance + monthly) * (1+monthly_r)
        vals.append(balance)
    img_path = f'static/charts/{user}_sip.png'
    plt.figure(figsize=(6,2.5))
    plt.plot(range(1, years*12+1), vals)
    plt.title('SIP Growth')
    plt.xlabel('Month')
    plt.ylabel('Value')
    plt.tight_layout()
    plt.savefig(img_path)
    plt.close()
    return img_path

def save_retirement_chart(monthly, rate, years, user):
    # Mirror SIP chart
    return save_sip_chart(monthly, rate, years, user)

def save_expense_pie(user):
    from services.banking import categorize_expense
    data = categorize_expense(user)
    if not data:
        return ''
    img_path = f'static/charts/{user}_exp_pie.png'
    plt.figure(figsize=(4,4))
    plt.pie(data.values(), labels=data.keys(), autopct='%1.0f%%', startangle=90)
    plt.title('Expenses Breakdown')
    plt.tight_layout()
    plt.savefig(img_path)
    plt.close()
    return img_path
