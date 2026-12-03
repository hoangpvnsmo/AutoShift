"""Publish provisional V1 repeatedly, then finalize once to initialize V2."""
from alembic import op
from migrations.schema import apply_schema
from autoshift5.db import install_guards
revision='0004'
down_revision='0003'


def upgrade():
    conn=op.get_bind()
    apply_schema(conn,'0004')
    install_guards(conn)


def downgrade():
    raise RuntimeError('Restore a verified backup; do not delete publication history.')
