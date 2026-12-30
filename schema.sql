CREATE TABLE etl_run_log (
run_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
pipeline_step VARCHAR(100) NOT NULL,
started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
finished_at TIMESTAMPTZ,
status VARCHAR(20) NOT NULL CHECK (status IN ('RUNNING','SUCCESS','FAILED')),
rows_extracted INT,
rows_loaded INT,
watermark TEXT,
error_message TEXT
);
CREATE TABLE dq_results (
check_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
run_id BIGINT REFERENCES etl_run_log(run_id),
rule_name VARCHAR(150) NOT NULL,
table_name VARCHAR(100) NOT NULL,
severity VARCHAR(10) NOT NULL CHECK (severity IN ('ERROR','WARN')),
passed BOOLEAN NOT NULL,
failed_rows INT NOT NULL DEFAULT 0,
checked_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
