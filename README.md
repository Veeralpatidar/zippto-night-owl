# Zippto Night Owl
[Three-page summary](Quick_Read.pdf) · [Full report with SQL](Report.pdf) · [CFO memo](CFO.pdf) · [Answer table](out/answers.csv) · [Interview guide](Walkthrough.md)

Night delivery lost INR 631,513 in eight weeks. The fee waiver increased orders per assigned customer by 14.85% while reducing night contribution before fixed costs by INR 12.48 per assigned user. Hold expansion and run a paid pilot.

## Launch on macOS or Linux
Use Python 3.12 from the extracted repository root.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app reads the included out/ snapshot, so deployment requires no source download, API key or database service. Buyer numbers are surrogate keys used for distinct counts. The snapshot contains order-level business data. Only publish it where competition data sharing is permitted.

## Rebuild and test
```bash
python build.py
python verify.py
python audit.py
python report.py
python test_app.py
```

build.py downloads the challenge archive and verifies SHA-256 if raw/orders.csv is absent. Alternatively put all nine v1.1 files directly into raw/. Run from the repository root. Keep raw files out of Git. The PDF text and app commentary are an editorial snapshot for v1.1. Revisit them if the input changes.

- clean.sql reads CSV and JSON, normalises time and city, removes duplicate events, links refunds and prices each delivery. The nights calendar preserves empty shifts. For the dashboard only, any idle cost is spread across the same city and week. The build stops if this fails to reconcile. There are no idle shifts here.
- answers.sql uses the same connection. Run clean.sql first, then answers.sql. build.py pairs each statement with its output. verify.py uses Pandas on raw rows to check all 12 and total contribution independently.
- build.py also creates one observation per assigned customer, tests balance, compares outcomes, checks the weekly pattern and backtests forecasts. out/ contains the underlying CSVs. The field wk is the Monday-based week since launch.
- app.py serves six pages. Choose Night for question 8. Selecting All gives repeat among buyers across both bands. Study pages keep full denominators. Store selection narrows the detail table only.
- chat.py maps a supported metric, dimension and filters to fixed SQL fragments. It uses no external LLM and sends no records to a provider. Ask one metric at a time. Unsupported wording may be misread. Inspect displayed SQL. test_app.py drives the Streamlit interface and checks sample answers.
- report.py uses the bundled OFL fonts to write a one-page memo, three-page summary and ten-page report including SQL. The report uses rounded figures. Raw queries retain full precision.

## Publish from a new folder
After extracting, open the folder containing app.py. Use a new public GitHub repository created after the round opened. With GitHub CLI installed and signed in, run the following once.

```bash
git init -b main
git add .
git status --short
git commit -m "Analyse Zippto night economics and fee experiment"
gh repo create zippto-night-owl --public --source=. --remote=origin --push
```

Connect the repository at https://share.streamlit.io/ and deploy main / app.py with Python 3.12 and public visibility. Open the GitHub file Report.pdf and copy its public page link. Check the repo, report and app in a signed-out browser before submitting. Confirm the Night filter shows 29,343 orders and a loss of INR 21.52 each.

## Three-line submission
Cleaned 340,249 event rows and independently checked all 12 DuckDB answers with Pandas.  
Built a Streamlit dashboard with city, time, week and experiment filters, a four-week forecast and a local data chat.  
Found a loss of INR 21.52 per night order and tested why free delivery raised frequency but reduced contribution.

## Reproducible audit

Run audit.py after build.py. It reads every source event, validates all dimension links, reconstructs the 316,981 delivered orders in Pandas, and compares the 173,726 post-launch rows with the app extract. It checks all 405 filter combinations including the unfiltered total, eight city/band cost bridges, all ten experiment rows and nine weekly contrasts, plus the rolling forecast. It removes sales from one shift in memory and confirms the full fixed cost still applies. The source files remain unchanged.

The free-delivery frequency lift uses the ratio of two user means. Its 95% log-ratio interval is 10.09% to 19.83%. The unit of randomisation is a customer. Conversion means at least one delivered night order. A repeat buyer has at least two purchases within the selected scope. Repeat during the promotion cannot prove lasting retention.
