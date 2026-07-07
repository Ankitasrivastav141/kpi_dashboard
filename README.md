# 📊 Business KPI Dashboard

An interactive Streamlit dashboard for tracking core business KPIs — revenue, profit, customer growth, and monthly trends — with Plotly visualizations and real-time filters.

## Features

- **Revenue KPI** — total revenue with period-over-period % change
- **Profit KPI** — total profit, profit margin %, period-over-period % change
- **Customer growth** — unique customers, new customers, growth vs. previous period
- **Monthly trends** — revenue vs. profit and customer growth over time
- **Breakdown analysis** — revenue/profit by region, product, and customer segment
- **Interactive filters** — date range, region, product, and segment (sidebar)
- **Plotly charts** — line, bar, grouped bar, pie, and rolling-average charts
- **Data export** — download the filtered dataset as CSV

## Project structure

```
kpi_dashboard/
├── app.py              # Main Streamlit app
├── generate_data.py    # Synthetic business data generator
├── data/
│   └── business_data.csv
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup (Windows / PowerShell)

```powershell
# 1. Create and activate a virtual environment
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate sample data
python generate_data.py

# 4. Run the app
streamlit run app.py
```

Confirm your prompt shows `(venv)` before running steps 2–4.

## Deploying to Streamlit Community Cloud

1. Push this folder to a GitHub repository:
   ```powershell
   git init
   git add .
   git commit -m "Initial commit: Business KPI Dashboard"
   git branch -M main
   git remote add origin <your-repo-url>
   git push -u origin main
   ```
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in, and click **New app**.
3. Select your repo, branch (`main`), and main file (`app.py`).
4. Click **Deploy**.

## Data

`generate_data.py` creates a synthetic dataset of ~6,000 transactions spanning Jan 2023–Dec 2024, with columns: `date`, `region`, `product`, `segment`, `customer_id`, `new_customer`, `units_sold`, `revenue`, `cost`, `profit`. Replace `data/business_data.csv` with your own data using the same schema to plug in real numbers.

## Tech stack

- [Streamlit](https://streamlit.io/) — app framework
- [Plotly](https://plotly.com/python/) — interactive charts
- [Pandas](https://pandas.pydata.org/) / [NumPy](https://numpy.org/) — data processing
