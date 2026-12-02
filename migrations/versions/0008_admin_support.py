"""Global ADMIN support defaults and inclusive dated exceptions."""
from alembic import op
from autoshift5.models import AdminSupportDefault,AdminSupportException
revision='0008'
down_revision='0007'


def upgrade():
    for cls in (AdminSupportDefault,AdminSupportException):
        cls.__table__.create(op.get_bind(),checkfirst=True)


def downgrade():raise RuntimeError('Restore a verified backup to retain permission audit history.')
