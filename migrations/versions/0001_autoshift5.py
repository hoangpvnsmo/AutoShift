"""AutoShift 5 initial normalized schema and immutable schedule guards."""
from alembic import op
from migrations.schema import apply_schema
from autoshift5.db import install_guards
revision = '0001'
down_revision = None


def upgrade():
    conn=op.get_bind()
    apply_schema(conn,'0001')
    install_guards(conn)


def downgrade():
    raise RuntimeError('Destructive downgrade disabled. Restore a verified database backup instead.')
