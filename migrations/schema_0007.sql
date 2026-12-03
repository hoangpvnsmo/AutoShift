-- Frozen SQLite schema for migration 0007. Do not derive old DDL from current ORM models.

CREATE TABLE IF NOT EXISTS overtime_entries (
	id VARCHAR(36) NOT NULL,
	employee_id INTEGER NOT NULL,
	day DATE NOT NULL,
	description TEXT NOT NULL,
	minutes INTEGER NOT NULL,
	status VARCHAR(12) NOT NULL,
	revision INTEGER NOT NULL,
	confirmed_by VARCHAR(200),
	confirmed_at DATETIME,
	created_at DATETIME NOT NULL,
	PRIMARY KEY (id),
	CHECK (minutes>0 AND status IN ('DRAFT','CONFIRMED','CANCELLED')),
	FOREIGN KEY(employee_id) REFERENCES employees (id)
);

CREATE INDEX IF NOT EXISTS ix_overtime_entries_day ON overtime_entries (day);

CREATE INDEX IF NOT EXISTS ix_overtime_entries_employee_id ON overtime_entries (employee_id);

CREATE TABLE IF NOT EXISTS overtime_policy (
	id INTEGER NOT NULL,
	payload JSON NOT NULL,
	PRIMARY KEY (id)
);

CREATE TABLE IF NOT EXISTS overtime_revisions (
	id INTEGER NOT NULL,
	entry_id VARCHAR(36) NOT NULL,
	revision INTEGER NOT NULL,
	payload JSON NOT NULL,
	created_at DATETIME NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (entry_id, revision),
	FOREIGN KEY(entry_id) REFERENCES overtime_entries (id)
);

CREATE INDEX IF NOT EXISTS ix_overtime_revisions_entry_id ON overtime_revisions (entry_id);
