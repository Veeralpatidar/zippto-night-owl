# Zippto Night Owl

[Live dashboard](https://zippto-night-owl-veeral.streamlit.app/) · [Full report](Report.pdf) · [CFO memo](reports/CFO.pdf) · [12 SQL answers](sql/)

Night delivery lost **₹21.52 per order** across 29,343 deliveries. Free delivery increased night orders per assigned user by **14.85%** but reduced night contribution before store costs by **₹12.48 per user**.

## Project guide

| Folder | What to open |
|---|---|
| [Data cleaning](data_cleaning/) | [clean.sql](data_cleaning/clean.sql) handles duplicate events, IST conversion, city names, refunds, test rows and store costs. |
| [SQL answers](sql/) | One query per question with the answer and calculation. |
| [Analysis](analysis/) | [build.py](analysis/build.py) builds the answer table, unit economics, A/B test, weekly checks and four-week forecast. |
| [Dashboard](dashboard/) | [app.py](app.py) launches the six Streamlit pages. [chat.py](dashboard/chat.py) turns supported questions into DuckDB queries. |
| [Reports](reports/) | [Three-page summary](reports/Quick_Read.pdf), [CFO memo](reports/CFO.pdf), [walkthrough](reports/Walkthrough.md), PDF generator and bundled fonts. |
| [Results](out/) | [Answer table](out/answers.csv), city economics, experiment results, forecasts and the dashboard extract. |
| [Tests](tests/) | [Pandas checks](tests/verify.py), [full data audit](tests/audit.py) and [dashboard tests](tests/test_app.py). |

## Run the dashboard

Use Python 3.12 from the repository root. The dashboard reads the prepared results in `out/`.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Rebuild and verify

```bash
python analysis/build.py
python tests/verify.py
python tests/audit.py
python reports/report.py
python -m tests.test_app
```

The build downloads the v1.1 dataset and checks the archive hash if `raw/orders.csv` is missing. You can also extract the nine supplied files into `raw/`. Keep the original data local. The prepared extract uses numeric buyer keys for repeat rates. Review written conclusions if the input changes.

Run [the cleaning script](data_cleaning/clean.sql) before the [numbered queries](sql/) in the same DuckDB session. The build reads these queries directly. In the dashboard, select Night to reproduce the night repeat rate. Study pages use the full assigned population where appropriate.
