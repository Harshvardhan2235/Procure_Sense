# ProcureSense

### AI-Driven Procurement Analytics & Supplier Intelligence Platform

ProcureSense is an end-to-end procurement analytics platform that combines **PostgreSQL, SQL-based analytics, feature engineering, machine learning, and an interactive Streamlit dashboard** to help organizations understand spending patterns and evaluate supplier reliability.

The platform transforms raw purchase-order data into actionable procurement insights through **spend analytics, supplier performance metrics, and ML-based reliability scoring**.

---

## 🚀 Overview

Procurement teams often have large volumes of transactional data but limited visibility into:

- Where money is being spent
- Which suppliers account for the largest share of spending
- How spending changes over time
- Which departments or categories drive procurement costs
- Which suppliers consistently deliver on time
- Which suppliers exhibit inconsistent pricing
- Which suppliers may represent procurement risk

**ProcureSense addresses these questions through a unified analytics and supplier intelligence workflow.**

```text
                    ┌─────────────────────┐
                    │   Procurement Data  │
                    │  Purchase Orders    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │     PostgreSQL      │
                    │   Relational DB     │
                    └──────────┬──────────┘
                               │
                 ┌─────────────┴─────────────┐
                 │                           │
                 ▼                           ▼
        ┌─────────────────┐        ┌─────────────────┐
        │ SQL Analytics   │        │ Feature         │
        │ & KPI Layer     │        │ Engineering     │
        └────────┬────────┘        └────────┬────────┘
                 │                          │
                 │                          ▼
                 │                 ┌─────────────────┐
                 │                 │ Random Forest   │
                 │                 │ Supplier Model  │
                 │                 └────────┬────────┘
                 │                          │
                 └────────────┬─────────────┘
                              ▼
                   ┌─────────────────────┐
                   │ Streamlit Dashboard │
                   │ Procurement Control │
                   │       Tower         │
                   └─────────────────────┘
```

---

# ✨ Key Capabilities

## 1. Procurement Spend Analytics

ProcureSense provides SQL-driven visibility into procurement spending across multiple dimensions:

- **Total procurement spend**
- **Number of purchase orders**
- **Number of suppliers**
- **Average order value**
- **Monthly spending trends**
- **Spend by supplier category**
- **Spend by department**
- **Top suppliers by total spend**

These metrics help identify major spending drivers and procurement concentration.

---

## 2. Supplier Reliability Scoring

The platform evaluates suppliers using purchase-history features including:

| Feature | Description |
|---|---|
| `on_time_rate` | Percentage of orders delivered on time |
| `price_variance` | Relative variation in supplier order prices |
| `order_count` | Number of historical purchase orders |
| `avg_order_value` | Average transaction value |

These features are aggregated at the **supplier level** directly from the PostgreSQL purchase history.

---

## 3. ML-Based Supplier Classification

ProcureSense uses a **Random Forest Classifier** to estimate supplier reliability.

A supplier is considered reliable when:

```text
On-Time Delivery Rate ≥ 85%
                AND
Price Variance ≤ 0.20
```

This explicit rule provides a transparent ground-truth definition for the prototype.

The machine-learning model then learns this classification from continuous supplier-level features and generates a **reliability probability** for every supplier.

### Model

```text
RandomForestClassifier
├── n_estimators = 200
├── max_depth = 5
└── random_state = 42
```

The data is divided into:

```text
75% → Training
25% → Held-out Testing
```

The pipeline reports:

- Accuracy
- Precision
- Recall
- F1 Score

This ensures that model performance is evaluated on data that was not used during training.

---

# 📊 Dashboard

The Streamlit dashboard acts as a procurement **control tower**, bringing financial and supplier intelligence together in a single interface.

### Business Overview

Displays:

- Total Spend
- Total Orders
- Total Suppliers
- Average Order Value
- On-Time Delivery %

### AI Supplier Health

Displays:

- Suppliers Scored
- Percentage Classified as Reliable
- Average Reliability Score
- Risk Flags
- Model Version

### Analytics

Interactive visualizations include:

- Monthly Spend Trend
- Spend by Category
- Spend by Department
- Top Suppliers by Spend
- Supplier Reliability Rankings

The dashboard also provides filters for:

- Supplier Category
- Department

---

# 🗄️ Database Architecture

ProcureSense uses a PostgreSQL relational database with three core tables.

### `suppliers`

Stores supplier master information.

```text
supplier_id
name
category
```

### `purchases`

Stores individual procurement transactions.

```text
purchase_id
supplier_id
item
amount
department
order_date
delivery_days
promised_days
on_time
```

### `supplier_scores`

Stores ML-generated supplier intelligence.

```text
supplier_id
on_time_rate
price_variance
order_count
avg_order_value
reliability_prob
reliability_label
predicted_label
model_version
```

The schema uses **primary keys, foreign keys, and indexes** to maintain relational integrity and improve query performance.

---

# 🔄 Data & ML Pipeline

The complete workflow is:

### Step 1 — Generate Procurement Data

Synthetic supplier and purchase-order data is generated using:

- Faker
- NumPy
- Python's random module

A fixed random seed makes the dataset reproducible.

The current seed process generates:

```text
80 Suppliers
1,500 Purchase Orders
```

across categories such as:

- Office Supplies
- IT Equipment
- Raw Materials
- Logistics
- Packaging
- MRO
- Professional Services

---

### Step 2 — Store Data in PostgreSQL

The generated data is loaded into the normalized relational schema.

```text
suppliers
     │
     │ supplier_id
     ▼
purchases
     │
     │ aggregated by supplier
     ▼
supplier-level features
```

---

### Step 3 — Feature Engineering

Purchase history is transformed into supplier-level analytical features using SQL.

For every supplier, the pipeline calculates:

```text
Order Count
Average Order Value
Price Variance
On-Time Delivery Rate
```

Only suppliers with at least **3 purchase orders** are included in the model dataset.

---

### Step 4 — Generate Reliability Labels

The prototype defines reliability using:

```text
Reliable =
    On-Time Rate ≥ 85%
    AND
    Price Variance ≤ 0.20
```

This provides a transparent and interpretable target for the ML model.

---

### Step 5 — Train the Model

A Random Forest classifier is trained using:

```text
on_time_rate
price_variance
order_count
avg_order_value
```

The model is evaluated on a held-out test set using standard classification metrics.

---

### Step 6 — Score Suppliers

The trained model generates:

```text
Reliability Probability
Predicted Reliability Label
```

for every eligible supplier.

---

### Step 7 — Persist Results

The resulting supplier scores are written back to PostgreSQL into:

```text
supplier_scores
```

This allows the dashboard to consume precomputed ML results instead of retraining the model every time the dashboard loads.

---

# 🧠 Why Random Forest?

Random Forest was selected because it works well with structured/tabular data and can capture **non-linear relationships between supplier performance indicators**.

For example, supplier reliability may not simply increase linearly with order count or average order value.

Random Forest also provides a practical baseline for this prototype while keeping the model relatively interpretable and easy to retrain.

---

# 🛠️ Tech Stack

### Data & Database

- **PostgreSQL** — relational procurement data warehouse
- **SQL** — analytical queries and aggregations
- **SQLAlchemy** — database connectivity
- **Pandas** — data manipulation

### Machine Learning

- **scikit-learn**
- Random Forest
- Train/Test Split
- Classification Metrics

### Dashboard

- **Streamlit**
- **Plotly**

### Data Generation

- **Faker**
- **NumPy**

### Testing

- **pytest**

### Configuration

- **python-dotenv**

---

# 📁 Project Structure

```text
procuresense/
│
├── app.py                  # Streamlit analytics dashboard
├── db.py                   # Central PostgreSQL connection
├── ml_pipeline.py          # Feature engineering + ML pipeline
├── trends.py               # SQL-based procurement analytics
├── seed_data.py            # Synthetic data generation
├── schema.sql               # PostgreSQL database schema
│
├── tests/
│   ├── conftest.py
│   ├── test_ml_pipeline.py
│   ├── test_schema.py
│   └── test_trends.py
│
├── requirements.txt
├── .env.example
└── README.md
```

---

# ⚙️ Installation & Setup

## 1. Clone the Repository

```bash
git clone <your-repository-url>
cd procuresense
```

---

## 2. Create a Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Configure PostgreSQL

Create a PostgreSQL database:

```sql
CREATE DATABASE procuresense;
```

Create your environment file:

```bash
cp .env.example .env
```

Then configure the database credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=procuresense
DB_USER=postgres
DB_PASSWORD=your_password
```

> **Important:** Never commit your `.env` file or database credentials to GitHub.

---

# 🌱 Seed the Database

Run:

```bash
python seed_data.py
```

This will:

1. Create the PostgreSQL schema
2. Generate supplier records
3. Generate purchase-order records
4. Insert the data into PostgreSQL

Expected output:

```text
Schema created.
Seeded 80 suppliers.
inserted 250/1500 purchases...
...
inserted 1500/1500 purchases...
Done.
```

---

# 🤖 Run the ML Pipeline

Run:

```bash
python ml_pipeline.py
```

The pipeline will:

1. Extract supplier purchase history
2. Engineer supplier-level features
3. Generate reliability labels
4. Train the Random Forest model
5. Evaluate the model
6. Score all suppliers
7. Write results to PostgreSQL

Example output:

```text
Built features for 80 suppliers.

Evaluation on held-out test set:
  accuracy: ...
  precision: ...
  recall: ...
  f1: ...
  n_train: ...
  n_test: ...

Wrote 80 supplier scores to the database.
```

---

# 📈 Launch the Dashboard

Run:

```bash
streamlit run app.py
```

The dashboard will open in your browser.

---

# 🧪 Run Tests

Run the complete test suite:

```bash
pytest tests/ -v
```

Tests cover:

- Database schema
- Foreign-key integrity
- Supplier data insertion
- Procurement KPI calculations
- Spend-by-category analytics
- Reliability-label logic
- ML pipeline execution

---

# 🔍 Example Business Questions

ProcureSense can help answer questions such as:

### Spend Management

> Which procurement categories consume the most budget?

### Supplier Management

> Which suppliers contribute the highest total spend?

### Performance

> What percentage of purchases are delivered on time?

### Risk

> Which suppliers have low reliability scores?

### Procurement Strategy

> Which suppliers combine high spending with weaker reliability?

These insights can support **supplier reviews, procurement negotiations, sourcing decisions, and operational risk monitoring**.

---

# 🔐 Data & Security

This repository uses **synthetic procurement data** generated locally for demonstration and development purposes.

No real supplier or transactional data is included.

Environment variables are used for database credentials rather than hard-coding credentials into the application.

---

# ⚠️ Current Limitations

ProcureSense is currently a **prototype / analytics demonstration**, rather than a production procurement platform.

Current limitations include:

- Synthetic procurement data
- Local PostgreSQL dependency
- No authentication or role-based access control
- No production deployment configuration
- ML model retrained manually
- Rule-based target labels rather than historical business outcomes
- No automated model monitoring
- No real-time procurement data ingestion

The reliability model should therefore be interpreted as a **proof-of-concept supplier scoring system**, not as a validated production decision model.

---

# 🔮 Future Enhancements

Potential extensions include:

### Data Engineering

- Automated ingestion from ERP/procurement systems
- Scheduled ETL pipelines
- Incremental database loads
- Data-quality monitoring
- Supplier master-data deduplication

### Machine Learning

- Predict late deliveries before they occur
- Detect abnormal purchase prices
- Supplier risk forecasting
- Supplier clustering and segmentation
- Model explainability using SHAP
- Automated model retraining

### Procurement Intelligence

- Supplier concentration analysis
- Price benchmarking
- Savings opportunity identification
- Purchase-price variance detection
- Contract compliance monitoring
- Category-level sourcing recommendations

### Productionization

- Docker deployment
- Cloud PostgreSQL
- CI/CD
- Authentication and RBAC
- Model registry
- Scheduled pipeline execution
- Production monitoring

---

# 📌 Key Takeaways

ProcureSense demonstrates an end-to-end workflow connecting:

```text
Raw Procurement Transactions
          ↓
PostgreSQL Data Model
          ↓
SQL Analytics
          ↓
Feature Engineering
          ↓
Machine Learning
          ↓
Supplier Reliability Scores
          ↓
Interactive Business Dashboard
          ↓
Procurement Insights
```

The project brings together **data engineering, analytics, machine learning, and business intelligence** into a single procurement-focused platform.

---

## 👨‍💻 Author

**Harsh Vardhan Singh**  
Computer Engineering  
Thapar Institute of Engineering & Technology

---

## ⭐ If you found this project useful

Consider giving the repository a ⭐ and exploring the implementation .

