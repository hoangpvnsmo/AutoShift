"""Confirmed outside-duty minutes and configurable shift allowances."""
from alembic import op
from autoshift5.models import OvertimePolicy,OvertimeEntry,OvertimeRevision
from autoshift5.db import install_guards
revision='0007'
down_revision='0006'


def upgrade():
    conn=op.get_bind()
    for cls in (OvertimePolicy,OvertimeEntry,OvertimeRevision):cls.__table__.create(conn,checkfirst=True)
    install_guards(conn)


def downgrade():raise RuntimeError('Restore a verified backup; keep overtime audit history.')
