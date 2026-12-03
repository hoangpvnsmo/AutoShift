"""Add explicit business lifecycle without guessing leadership approvals."""
from alembic import op
from migrations.schema import apply_schema
from autoshift5.db import install_guards
revision='0002'
down_revision='0001'


def upgrade():
    conn=op.get_bind()
    apply_schema(conn,'0002')
    columns={r[1] for r in conn.exec_driver_sql('PRAGMA table_info(business_schedules)')}
    if 'v0_id' in columns:
        conn.exec_driver_sql("INSERT INTO business_schedules (month_id,v0_id,revision,updated_at,boundary_dirty) SELECT id,baseline_version_id,0,CURRENT_TIMESTAMP,0 FROM planning_months WHERE id NOT IN (SELECT month_id FROM business_schedules)")
    else:
        conn.exec_driver_sql("INSERT INTO business_schedules (month_id,revision,updated_at,boundary_dirty) SELECT id,0,CURRENT_TIMESTAMP,0 FROM planning_months WHERE id NOT IN (SELECT month_id FROM business_schedules)")
    install_guards(conn)


def downgrade():
    raise RuntimeError('Restore verified backup; do not delete business history.')
