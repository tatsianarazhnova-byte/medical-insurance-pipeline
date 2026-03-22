CREATE TABLE raw.insurance (
    age TEXT,
    sex TEXT,
    bmi TEXT,
    children TEXT,
    smoker TEXT,
    region TEXT,
    charges TEXT,
    loaded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE staging.insurance (
    id SERIAL PRIMARY KEY,
    age SMALLINT NOT NULL CHECK (age BETWEEN 0 AND 150),
    sex VARCHAR(10) NOT NULL CHECK (sex IN ('male', 'female')),
    bmi NUMERIC(5,2) NOT NULL CHECK (bmi > 0),
    children SMALLINT NOT NULL DEFAULT 0,
    smoker BOOLEAN NOT NULL,
    region VARCHAR(20) NOT NULL CHECK (region IN (
                        'southwest', 'southeast',
                        'northwest', 'northeast'
)),
    charges NUMERIC(10,2) NOT NULL CHECK (charges > 0),
    loaded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE mart.region_stats (
    region VARCHAR(20) PRIMARY KEY,
    total_patients INTEGER,
    avg_charges NUMERIC(10,2),
    max_charges NUMERIC(10,2),
    min_charges NUMERIC(10,2),
    smoker_count INTEGER,
    avg_bmi NUMERIC(5,2),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE mart.age_group_stats (
    age_group VARCHAR(20) PRIMARY KEY,
    total_patients INTEGER,
    avg_charges NUMERIC(10,2),
    avg_bmi NUMERIC(5,2),
    smoker_pct NUMERIC(5,2),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE mart.fraud_flags (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES staging.insurance(id),
    fraud_reason TEXT,
    charges NUMERIC(10,2),
    flagged_at TIMESTAMPTZ DEFAULT NOW()
);