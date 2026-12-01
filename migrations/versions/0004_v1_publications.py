"""Publish provisional V1 repeatedly, then finalize once to initialize V2."""
from alembic import op
from autoshift5.models import V1Publication
from autoshift5.db import install_guards
revision='0004'
down_revision='0003'


def upgrade():
    conn=op.get_bind()
    V1Publication.__table__.create(conn,checkfirst=True)
    install_guards(conn)


def downgrade():
    raise RuntimeError('Restore a verified backup; do not delete publication history.')
