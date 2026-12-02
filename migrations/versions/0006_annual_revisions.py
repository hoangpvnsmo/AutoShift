"""Annual V0 manifests; existing versions and snapshots remain append-only."""
from alembic import op
from autoshift5.models import AnnualRevision
from autoshift5.db import install_guards
revision='0006'
down_revision='0005'


def upgrade():
    AnnualRevision.__table__.create(op.get_bind(),checkfirst=True)
    install_guards(op.get_bind())


def downgrade():
    raise RuntimeError('Restore a verified backup; retain annual revision history.')
