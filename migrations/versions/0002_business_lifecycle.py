"""Add explicit business lifecycle without guessing leadership approvals."""
from alembic import op
from autoshift5.models import BusinessSchedule, OperationalAssignment, SwapLog
revision='0002'
down_revision='0001'


def upgrade():
    conn=op.get_bind()
    for table in (BusinessSchedule.__table__,OperationalAssignment.__table__,SwapLog.__table__):
        table.create(conn,checkfirst=True)
    conn.exec_driver_sql('''INSERT INTO business_schedules (month_id,v0_id,revision,updated_at,boundary_dirty)
        SELECT id,baseline_version_id,0,CURRENT_TIMESTAMP,0 FROM planning_months
        WHERE id NOT IN (SELECT month_id FROM business_schedules)''')
    from autoshift5.db import install_guards
    install_guards(conn)


def downgrade():
    raise RuntimeError('Restore verified backup; do not delete business history.')
