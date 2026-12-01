"""Explicit recovery of finalized V1, preserving prior V1 and operational history."""
from alembic import op
from autoshift5.models import V1Reopen
from autoshift5.db import install_guards
revision = '0005'
down_revision = '0004'


def upgrade():
    conn = op.get_bind()
    V1Reopen.__table__.create(conn, checkfirst=True)
    install_guards(conn)


def downgrade():
    raise RuntimeError('Restore a verified backup; do not delete approval recovery history.')
