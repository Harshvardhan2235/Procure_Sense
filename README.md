# ProcureSense — AI-Driven Procurement Analytics Platform

Spend trend analytics + an ML-based supplier reliability scoring pipeline,
served through a Streamlit dashboard, on a real PostgreSQL relational schema.

## Stack
Python · PostgreSQL · SQLAlchemy · scikit-learn · Streamlit

## Schema
Three related tables:
- `suppliers` — supplier master data
- `purchases` — every purchase order, FK to `suppliers`
- `supplier_scores` — output of the ML pipeline, FK to `suppliers`

## Setup

1. **Have PostgreSQL running locally** and create a database:
   ```bash
   createdb procuresense
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure connection:**
   ```bash
   cp .env.example .env
   # edit .env with your actual DB credentials
   ```

4. **Seed the database** (creates schema + generates ~4,000 synthetic purchase records):
   ```bash
   python seed_data.py
   ```

5. **Run the ML pipeline** (trains the reliability classifier, prints eval metrics, writes scores to DB):
   ```bash
   python ml_pipeline.py
   ```

6. **Launch the dashboard:**
   ```bash
   streamlit run app.py
   ```

7. **Run tests:**
   ```bash
   pytest tests/ -v
   ```

## How the ML pipeline works
- Per-supplier features are engineered from purchase history: on-time delivery rate,
  price variance, order count, average order value.
- A supplier is labeled "reliable" by an explicit rule (on-time rate ≥ 85% AND price
  variance ≤ 0.20) — this rule defines the ground truth the model is trained to predict.
- A `RandomForestClassifier` is trained on a 75/25 train/test split; precision, recall,
  F1, and accuracy are reported on the held-out test set (not just claimed).
- Scores are written back to `supplier_scores` and surfaced in the dashboard.

## Notes
- Synthetic data is generated with `Faker` + `numpy` using a fixed random seed, so
  results are reproducible.
- No Docker, no auth, no deployment config — this is a local analytics project.
