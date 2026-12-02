"""Global ADMIN support defaults and inclusive dated exceptions."""
from alembic import op
from migrations.schema import apply_schema
from autoshift5.db import install_guards
revision='0008'
down_revision='0007'


def upgrade():
    conn=op.get_bind()
    apply_schema(conn,'0008')
    install_guards(conn)


def downgrade():raise RuntimeError('Restore a verified backup to retain permission audit history.')
