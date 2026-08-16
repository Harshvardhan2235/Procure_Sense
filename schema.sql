-- ProcureSense schema: 3-table relational model on PostgreSQL

DROP TABLE IF EXISTS supplier_scores CASCADE;
DROP TABLE IF EXISTS purchases CASCADE;
DROP TABLE IF EXISTS suppliers CASCADE;

CREATE TABLE suppliers (
    supplier_id     SERIAL PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    category        VARCHAR(50)  NOT NULL
);

CREATE TABLE purchases (
    purchase_id     SERIAL PRIMARY KEY,
    supplier_id     INTEGER NOT NULL REFERENCES suppliers(supplier_id),
    item            VARCHAR(100) NOT NULL,
    amount          NUMERIC(10, 2) NOT NULL,
    department      VARCHAR(50) NOT NULL,
    order_date      DATE NOT NULL,
    delivery_days   INTEGER NOT NULL,
    promised_days   INTEGER NOT NULL,
    on_time         BOOLEAN NOT NULL
);

CREATE TABLE supplier_scores (
    supplier_id       INTEGER PRIMARY KEY REFERENCES suppliers(supplier_id),
    on_time_rate      NUMERIC(5, 2),
    price_variance    NUMERIC(10, 2),
    order_count       INTEGER,
    avg_order_value   NUMERIC(10, 2),
    reliability_prob  NUMERIC(5, 4),   -- model's predicted probability of being "reliable"
    reliability_label BOOLEAN,          -- rule-based ground-truth label used for training
    predicted_label   BOOLEAN,          -- model's predicted label
    model_version     VARCHAR(20)
);

CREATE INDEX idx_purchases_supplier ON purchases(supplier_id);
CREATE INDEX idx_purchases_date ON purchases(order_date);
