"""Annual V0 manifests; existing versions and snapshots remain append-only."""
from alembic import op
from migrations.schema import apply_schema
from autoshift5.db import install_guards
revision='0006'
down_revision='0005'


def upgrade():
    conn=op.get_bind()
    apply_schema(conn,'0006')
    install_guards(conn)


def downgrade():
    raise RuntimeError('Restore a verified backup; retain annual revision history.')
