-- Frozen SQLite schema for migration 0005. Do not derive old DDL from current ORM models.

CREATE TABLE IF NOT EXISTS v1_reopens (
	id VARCHAR(36) NOT NULL,
	month_id INTEGER NOT NULL,
	source_version_id VARCHAR(36) NOT NULL,
	draft_version_id VARCHAR(36) NOT NULL,
	source_approved_at DATETIME NOT NULL,
	source_approved_by VARCHAR(200) NOT NULL,
	old_operational_revision INTEGER NOT NULL,
	operational_snapshot JSON NOT NULL,
	created_at DATETIME NOT NULL,
	finalized_version_id VARCHAR(36),
	finalized_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(month_id) REFERENCES business_schedules (month_id),
	FOREIGN KEY(source_version_id) REFERENCES schedule_versions (id),
	FOREIGN KEY(draft_version_id) REFERENCES schedule_versions (id),
	FOREIGN KEY(finalized_version_id) REFERENCES schedule_versions (id)
);

CREATE INDEX IF NOT EXISTS ix_v1_reopens_month_id ON v1_reopens (month_id);
