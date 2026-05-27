from pathlib import Path
import random
import numpy as np
import pandas as pd

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

random.seed(41)
np.random.seed(41)

segments = ["Individual", "Small Business", "Mid Market", "Enterprise"]
plans = ["Basic", "Standard", "Premium", "Enterprise"]
contracts = ["Month-to-Month", "Annual", "Two-Year"]
payments = ["Credit Card", "Bank Transfer", "Electronic Check", "Invoice"]
regions = ["Northeast", "Southeast", "Midwest", "Southwest", "West"]

def get_monthly_charge(plan, segment):
    plan_base = {
        "Basic": 29,
        "Standard": 59,
        "Premium": 99,
        "Enterprise": 189
    }

    segment_adjustment = {
        "Individual": -7,
        "Small Business": 0,
        "Mid Market": 18,
        "Enterprise": 65
    }

    charge = plan_base[plan] + segment_adjustment[segment] + np.random.normal(0, 8)
    return round(max(charge, 15), 2)

def get_risk_score(customer):
    score = 10

    if customer["contract_type"] == "Month-to-Month":
        score += 24
    elif customer["contract_type"] == "Annual":
        score += 9

    if customer["tenure_months"] <= 6:
        score += 18
    elif customer["tenure_months"] <= 12:
        score += 10

    if customer["support_tickets"] >= 5:
        score += 17
    elif customer["support_tickets"] >= 3:
        score += 10

    if customer["late_payments"] >= 3:
        score += 15
    elif customer["late_payments"] >= 1:
        score += 7

    if customer["satisfaction_score"] <= 2:
        score += 20
    elif customer["satisfaction_score"] == 3:
        score += 9

    if customer["plan_type"] == "Basic":
        score += 7

    if customer["monthly_charge"] >= 125 and customer["contract_type"] == "Month-to-Month":
        score += 8

    if customer["payment_method"] == "Electronic Check":
        score += 8

    return min(score, 100)

def get_risk_level(score):
    if score >= 70:
        return "High"
    if score >= 40:
        return "Medium"
    return "Low"

def get_support_tickets(plan, contract):
    plan_average = {
        "Basic": 2.2,
        "Standard": 1.8,
        "Premium": 1.4,
        "Enterprise": 1.2
    }

    tickets = int(np.random.poisson(plan_average[plan]))

    if contract == "Month-to-Month" and random.random() < 0.24:
        tickets += random.randint(1, 4)

    return tickets

customers = []
start_date = pd.Timestamp("2021-01-01")
end_date = pd.Timestamp("2025-12-31")
days_available = (end_date - start_date).days

for number in range(1, 1201):
    segment = random.choices(segments, weights=[0.22, 0.38, 0.27, 0.13], k=1)[0]
    plan = random.choices(plans, weights=[0.34, 0.36, 0.22, 0.08], k=1)[0]
    contract = random.choices(contracts, weights=[0.48, 0.36, 0.16], k=1)[0]
    payment = random.choice(payments)
    region = random.choice(regions)

    signup_date = start_date + pd.Timedelta(days=random.randint(0, days_available))
    tenure_months = max(1, int((pd.Timestamp("2026-01-01") - signup_date).days / 30))

    monthly_charge = get_monthly_charge(plan, segment)
    support_tickets = get_support_tickets(plan, contract)

    late_payments = int(np.random.poisson(0.45))
    if payment == "Electronic Check":
        late_payments += random.choice([0, 0, 1, 1, 2])

    satisfaction_score = int(np.clip(round(np.random.normal(4.0, 0.9)), 1, 5))

    if support_tickets >= 4:
        satisfaction_score = max(1, satisfaction_score - random.choice([1, 1, 2]))

    if late_payments >= 3:
        satisfaction_score = max(1, satisfaction_score - 1)

    customer = {
        "customer_id": f"CUST-{number:05d}",
        "signup_date": signup_date,
        "region": region,
        "customer_segment": segment,
        "plan_type": plan,
        "contract_type": contract,
        "payment_method": payment,
        "monthly_charge": monthly_charge,
        "tenure_months": tenure_months,
        "support_tickets": support_tickets,
        "late_payments": late_payments,
        "satisfaction_score": satisfaction_score
    }

    risk_score = get_risk_score(customer)
    customer["churn_risk_score"] = risk_score
    customer["risk_level"] = get_risk_level(risk_score)

    churn_probability = 0.04 + (risk_score / 100) * 0.55

    if contract == "Two-Year":
        churn_probability -= 0.08
    if segment == "Enterprise":
        churn_probability -= 0.05
    if satisfaction_score <= 2:
        churn_probability += 0.12

    churned = random.random() < max(0.02, min(churn_probability, 0.82))

    customer["churned"] = churned
    customer["total_revenue"] = round(monthly_charge * tenure_months, 2)

    if churned:
        churn_date = signup_date + pd.Timedelta(days=random.randint(30, max(31, tenure_months * 30)))
        customer["churn_date"] = min(churn_date, pd.Timestamp("2025-12-31"))
    else:
        customer["churn_date"] = pd.NaT

    customers.append(customer)

df = pd.DataFrame(customers)
df.to_csv(DATA_DIR / "customers.csv", index=False)

print(f"Created data/customers.csv with {len(df)} customers.")
