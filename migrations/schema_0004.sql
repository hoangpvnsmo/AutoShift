-- Frozen SQLite schema for migration 0004. Do not derive old DDL from current ORM models.

CREATE TABLE IF NOT EXISTS v1_publications (
	id VARCHAR(36) NOT NULL,
	month_id INTEGER NOT NULL,
	version_id VARCHAR(36) NOT NULL,
	input_revision INTEGER NOT NULL,
	published_at DATETIME NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (month_id, version_id),
	FOREIGN KEY(month_id) REFERENCES planning_months (id),
	FOREIGN KEY(version_id) REFERENCES schedule_versions (id)
);

CREATE INDEX IF NOT EXISTS ix_v1_publications_month_id ON v1_publications (month_id);
