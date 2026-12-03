-- Frozen SQLite schema for migration 0006. Do not derive old DDL from current ORM models.

CREATE TABLE IF NOT EXISTS annual_revisions (
	id INTEGER NOT NULL,
	plan_id INTEGER NOT NULL,
	number INTEGER NOT NULL,
	source_id INTEGER,
	run_id VARCHAR(36),
	effective_date DATE NOT NULL,
	reason TEXT NOT NULL,
	versions JSON NOT NULL,
	created_at DATETIME NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (plan_id, number),
	UNIQUE (run_id),
	FOREIGN KEY(plan_id) REFERENCES annual_plans (id),
	FOREIGN KEY(source_id) REFERENCES annual_revisions (id),
	FOREIGN KEY(run_id) REFERENCES solver_runs (id)
);

CREATE INDEX IF NOT EXISTS ix_annual_revisions_plan_id ON annual_revisions (plan_id);
