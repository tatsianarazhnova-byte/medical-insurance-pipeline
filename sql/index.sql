CREATE INDEX idx_staging_region ON staging.insurance(region);
CREATE INDEX idx_staging_smoker ON staging.insurance(smoker);
CREATE INDEX idx_staging_age ON staging.insurance(age);
CREATE INDEX idx_staging_charges ON staging.insurance(charges);