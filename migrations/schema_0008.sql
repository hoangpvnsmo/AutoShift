-- Frozen SQLite schema for migration 0008. Do not derive old DDL from current ORM models.

CREATE TABLE IF NOT EXISTS admin_support_defaults (
	employee_id INTEGER NOT NULL,
	allowed BOOLEAN NOT NULL,
	PRIMARY KEY (employee_id),
	FOREIGN KEY(employee_id) REFERENCES employees (id)
);

CREATE TABLE IF NOT EXISTS admin_support_exceptions (
	id INTEGER NOT NULL,
	employee_id INTEGER NOT NULL,
	valid_from DATE NOT NULL,
	valid_until DATE NOT NULL,
	allowed BOOLEAN NOT NULL,
	PRIMARY KEY (id),
	CHECK (valid_until>=valid_from),
	UNIQUE (employee_id, valid_from, valid_until),
	FOREIGN KEY(employee_id) REFERENCES employees (id)
);

CREATE INDEX IF NOT EXISTS ix_admin_support_exceptions_employee_id ON admin_support_exceptions (employee_id);
