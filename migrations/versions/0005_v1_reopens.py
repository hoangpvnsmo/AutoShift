"""Explicit recovery of finalized V1, preserving prior V1 and operational history."""
from alembic import op
from migrations.schema import apply_schema
from autoshift5.db import install_guards
revision = '0005'
down_revision = '0004'


def upgrade():
    conn=op.get_bind()
    apply_schema(conn,'0005')
    install_guards(conn)


def downgrade():
    raise RuntimeError('Restore a verified backup; do not delete approval recovery history.')
