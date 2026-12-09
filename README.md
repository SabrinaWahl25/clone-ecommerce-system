# Store KPI Dashboard

A small retail analytics application using Streamlit and Pandas.

## Features

- Yesterday's total revenue, unique order count and average order value (AOV).
- Daily revenue for the 30 calendar days ending yesterday.
- Yesterday's revenue by product category.
- Region and category dropdowns work together to update all five outputs. Category labels are horizontal and each category has a fixed color.

## Files

- `app.py` — Streamlit interface.
- `dashboard_data.py` — CSV loading, demo date alignment and KPI calculations.
- `sales_data.csv` — synthetic orders (one row per order).
- `generate_data.py` — reproducible Python generator created with ChatGPT assistance.
- `requirements.txt` — Python packages for local and cloud use.
- `.gitignore` — excludes virtual environments and secrets.

## Run in VS Code

Install Python 3.11 or 3.12, Git, and the Microsoft Python extension for VS Code. Open this folder in VS Code and use Terminal > New Terminal.

Windows (PowerShell):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

macOS/Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open http://localhost:8501 if the browser does not open automatically. Stop the app with Ctrl+C. Select `.venv` as the interpreter in VS Code (Python: Select Interpreter).

## Dummy data

The data is entirely fictional. ChatGPT designed the schema and wrote the seeded Python generator; no AI API is used at runtime. There is one product category per order, and revenue equals quantity × unit price. The dataset includes five categories and four regions.

The committed CSV is ready to use. To regenerate it, run `python generate_data.py` (or use your virtual environment's Python executable). An optional `--end-date YYYY-MM-DD` sets the final date. The app shifts the sample dates in memory so the newest demo date is always yesterday in Europe/Berlin. It does not change the CSV. For a real store, remove `prepare_demo_dates` and use genuine transaction dates.

## Push to GitHub

If you already cloned a repository in VS Code, copy these files into it (do not copy a new `.git` folder), then use Source Control to stage, commit and sync. Make sure `sales_data.csv` and `requirements.txt` are committed.

For a new repository, create an empty GitHub repository named `store-kpi-dashboard`, then use these commands from the project folder (replace YOUR-USERNAME):

```bash
git init
git add .
git commit -m "Build retail KPI dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/store-kpi-dashboard.git
git push -u origin main
```

## Deploy on Streamlit Community Cloud

1. Visit https://share.streamlit.io/ and sign in with GitHub.
2. Create/deploy an app and select your repository and branch (`main`).
3. Set the main file path to `app.py` and deploy. Python 3.11 or 3.12 is suitable if offered.
4. Open the public application URL. Future commits pushed to GitHub can update the deployed app.

## Quick checks

Change either dropdown or combine both and verify that the three KPIs and both charts update. The category bars should sum to yesterday's revenue. The final point on the line chart should also equal yesterday's revenue. The line chart always contains 30 calendar days.

AOV = yesterday's revenue / yesterday's unique orders (zero if there are no orders).
