"""Confirmed outside-duty minutes and configurable shift allowances."""
from alembic import op
from migrations.schema import apply_schema
from autoshift5.db import install_guards
revision='0007'
down_revision='0006'


def upgrade():
    conn=op.get_bind()
    apply_schema(conn,'0007')
    install_guards(conn)


def downgrade():raise RuntimeError('Restore a verified backup; keep overtime audit history.')
