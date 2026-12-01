"""Reserved revision retained for databases upgraded during workflow development.

The unused amendment workflow was withdrawn before release. No business data
was created by it. Revision 0004 installs the provisional-publication workflow.
"""
revision='0003'
down_revision='0002'


def upgrade():
    pass


def downgrade():
    raise RuntimeError('Restore a verified backup instead of deleting migration history.')
