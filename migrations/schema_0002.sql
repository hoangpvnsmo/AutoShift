-- Frozen SQLite schema for migration 0002. Do not derive old DDL from current ORM models.

CREATE TABLE IF NOT EXISTS business_schedules (
	month_id INTEGER NOT NULL,
	v0_id VARCHAR(36),
	v1_id VARCHAR(36),
	approved_at DATETIME,
	approved_by VARCHAR(200),
	revision INTEGER NOT NULL,
	updated_at DATETIME NOT NULL,
	boundary_dirty BOOLEAN NOT NULL,
	PRIMARY KEY (month_id),
	FOREIGN KEY(month_id) REFERENCES planning_months (id),
	FOREIGN KEY(v0_id) REFERENCES schedule_versions (id),
	FOREIGN KEY(v1_id) REFERENCES schedule_versions (id)
);

CREATE TABLE IF NOT EXISTS operational_assignments (
	month_id INTEGER NOT NULL,
	employee_id INTEGER NOT NULL,
	day DATE NOT NULL,
	code VARCHAR(5) NOT NULL,
	PRIMARY KEY (month_id, employee_id, day),
	FOREIGN KEY(month_id) REFERENCES business_schedules (month_id),
	FOREIGN KEY(employee_id) REFERENCES employees (id),
	FOREIGN KEY(code) REFERENCES work_codes (code)
);

CREATE TABLE IF NOT EXISTS swap_logs (
	id VARCHAR(36) NOT NULL,
	month_id INTEGER NOT NULL,
	actor VARCHAR(200) NOT NULL,
	consent JSON NOT NULL,
	reason TEXT NOT NULL,
	changes JSON NOT NULL,
	before_revision INTEGER NOT NULL,
	after_revision INTEGER NOT NULL,
	created_at DATETIME NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(month_id) REFERENCES business_schedules (month_id)
);

CREATE INDEX IF NOT EXISTS ix_swap_logs_month_id ON swap_logs (month_id);
