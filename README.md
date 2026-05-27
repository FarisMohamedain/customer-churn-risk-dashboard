# Customer Churn Risk Dashboard

A customer analytics dashboard built to identify churn risk, revenue exposure, and retention opportunities for a subscription-based business.

The project uses a realistic customer dataset, an explainable risk score, SQLite storage, and an interactive Streamlit dashboard. The goal is to turn customer activity into clear business decisions.

## Overview

Subscription companies lose revenue when customers cancel. This dashboard helps a team understand which customers are at risk, what patterns are driving churn, and where retention efforts should be focused first.

The analysis focuses on:

- Customer churn rate
- Monthly recurring revenue
- Revenue at risk
- High-risk customer segments
- Contract and plan performance
- Support ticket impact
- Satisfaction trends
- Retention priority customers

## Tools

- Python
- Pandas
- SQLite
- Streamlit
- Plotly

## Features

- Interactive filters for segment, plan, contract, status, and risk level
- KPI cards for customer count, churn rate, revenue, revenue at risk, and average risk score
- Churn breakdowns by segment, contract type, plan type, and support activity
- Revenue analysis by plan
- Retention priority table sorted by risk and customer value
- Business recommendations based on the filtered data
- Exportable customer table

## Risk Score

Each active customer receives a churn risk score from 0 to 100.

The score increases when a customer has:

- Month-to-month contract
- Low tenure
- Multiple support tickets
- Late payments
- Low satisfaction score
- Basic plan
- High monthly charge
- Electronic check payment method

Risk levels:

```text
Low: 0 to 39
Medium: 40 to 69
High: 70 to 100
```

The scoring logic is intentionally explainable so a business team can understand why a customer is marked as high risk.

## Project Structure

```text
customer-churn-risk-dashboard/
├── app.py
├── build_database.py
├── generate_data.py
├── requirements.txt
├── README.md
└── data/
    ├── customers.csv
    └── churn.db
```

## Run Locally

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate the dataset:

```bash
python generate_data.py
```

Create the database:

```bash
python build_database.py
```

Run the app:

```bash
streamlit run app.py
```

## Resume Bullet

Built a customer churn risk dashboard using Python, Pandas, SQLite, Streamlit, and Plotly to identify high-risk customers, analyze churn drivers, estimate revenue at risk, and support retention decisions.
