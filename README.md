# Store KPI Dashboard + AI Sales Assistant (Task 2)

A separate clone of Task 1. The original 821 synthetic sales orders, three KPIs, 30-day chart, individually colored category bars with horizontal labels, and two dashboard filters are preserved. The new AI Sales Assistant tab answers revenue questions with tables and charts. All arithmetic is done by pandas, not by the model.

## Run on Windows in VS Code

1. Extract the ZIP and open the `kpi-dashboard-ai` folder in VS Code (File > Open Folder).
2. Select Terminal > New Terminal. Run these commands one at a time:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open http://localhost:8501 if the browser does not open. Stop with Ctrl+C. Do not run `app.py` with the normal Python Run button. If the old dashboard is still running, stop it first or use the new URL shown in the terminal.

Optional isolated environment: `python -m venv .venv` then ` .\.venv\Scripts\python.exe -m pip install -r requirements.txt` and ` .\.venv\Scripts\python.exe -m streamlit run app.py` (omit the leading spaces).

## AI assistant setup

- **Local demo:** works immediately with no key or AI service. A limited rule-based parser supports simple revenue/order/AOV requests. It is not generative AI.
- **OpenAI API:** uses the OpenAI Responses API and structured outputs to interpret your sales question. Create an API key at https://platform.openai.com/api-keys and enable API billing if necessary. A ChatGPT subscription does not include API usage. Choose OpenAI API in the chat tab and paste your key into the password field. The model defaults to `gpt-5.4-mini`; change it if your account uses another compatible model. API usage can incur charges.
- Optionally copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and enter your key there, or set the `OPENAI_API_KEY` environment variable. The real secrets file and `.env` are gitignored. Never commit or share credentials. On a publicly deployed app, do not configure a shared billable key unless access and usage limits are managed; visitors can use local demo or their own API key.
- The API receives the question, available dates, and filter names only. The CSV and calculated results stay in the application. No generated SQL or code is executed. API errors are displayed instead of fabricating data.

## Try these questions

- What was the total revenue over the last 30 days?
- Show revenue for the previous week by product category.
- Break down revenue by region for the last 7 days.
- How much revenue did Electronics generate in North yesterday?
- Show daily revenue for the last 14 days.

All responses show the actual date range, scope, revenue, order count and average order value. Breakdowns include a table and a chart. The chat is independent of the dashboard filters and previous questions; write complete questions. No interval specified means the last 30 days. Last N days means N completed calendar days ending yesterday. Previous week means the preceding Monday–Sunday, not a rolling 7-day window. Explicit ISO date ranges are supported (e.g. `revenue from 2026-12-01 to 2026-12-05` when available). Dates outside the 30-day dataset are rejected instead of silently reporting partial totals. The original demo dates shift in memory to end yesterday, Europe/Berlin; no actual sales are represented.

## GitHub and Streamlit Community Cloud

Keep Task 1 intact. Create a separate empty repository, e.g. `kpi-dashboard-ai`, and use VS Code Source Control > Initialize Repository > stage files > Commit > Publish Branch. Or run:

```bash
git init
git add .
git commit -m "Add AI sales assistant to KPI dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/kpi-dashboard-ai.git
git push -u origin main
```

Deploy at https://share.streamlit.io/ using the new repo, `main`, and `app.py`. Use Python 3.11 or 3.12 if available. Local mode works without any secrets. For private deployments, Streamlit Advanced settings > Secrets can hold an optional API key and model. Keep `sales_data.csv` and `requirements.txt` in the repository.

## Files

- `app.py`: original dashboard with tabs.
- `chat_ui.py`: Streamlit chat, session history, model settings and output charts.
- `assistant.py`: local query parser, OpenAI structured query planner and verified pandas calculations.
- `dashboard_data.py`: original dashboard calculations.
- `generate_data.py`, `sales_data.csv`: original reproducible synthetic dataset.
- `test_assistant.py`: offline unit tests (standard library unittest).
- `requirements.txt`, `.gitignore`, `.streamlit/secrets.toml.example`: environment and secret configuration.

Run tests with `python -m unittest -v test_assistant`. These tests do not require a key. Actual AI calls and the browser UI need to be tested on your machine.
