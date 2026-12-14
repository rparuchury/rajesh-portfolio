# Rajesh Paruchury · Software and Data Engineering Portfolio

Three runnable Python demos plus a self-contained portfolio homepage. Open `index.html` to view the website. Each demo uses bundled or generated synthetic data.

| Project | What runs locally |
| --- | --- |
| [Stock Market Data Pipeline](stock_pipeline.py) | Validates daily CSV prices and upserts them into SQLite by ticker and date. |
| [Pipeline Monitoring Assistant](pipeline_monitor.py) | Applies deterministic freshness checks to a sample Airflow-style record and reports the evidence behind its diagnosis. |
| [Card Transaction Fraud Detection](fraud_detection.py) | Compares a rules baseline with logistic regression at an equal review budget and exports the model's review queue. |

## Run locally

Use Python 3.10 or newer. Only the fraud demo requires scikit-learn.

```bash
python -m pip install -r requirements.txt
python stock_pipeline.py
python pipeline_monitor.py
python fraud_detection.py
```

The stock demo writes `output/prices.sqlite`. The fraud demo writes `output/fraud_review.csv`; model scores are for demonstration. It reports precision, recall, and legitimate transactions flagged on a generated holdout dataset. These numbers do not establish performance on real banking data.

## Architecture scope

The stock demo reproduces validation and repeatable loading locally. A cloud implementation would replace the CSV fixture and SQLite sink with a market data adapter, Amazon S3, and PostgreSQL, with PySpark and Airflow for distributed processing and orchestration.

The monitoring assistant runs its evidence checks locally. Airflow and Amazon Bedrock are integration ideas for the broader AI agent concept; the demo makes no external model calls.

## Portfolio hosting

The site is static. Serve the repository root with `python -m http.server 8000` for a local preview. GitHub Pages can serve the same root when enabled for the repository.
