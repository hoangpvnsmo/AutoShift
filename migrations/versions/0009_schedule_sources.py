"""One stored V0 pointer and relational guards. No schedule history is rewritten."""
from alembic import op
from autoshift5.db_guards import install_guards
import re
revision='0009'
down_revision='0008'


def upgrade():
    conn=op.get_bind()
    columns={r[1] for r in conn.exec_driver_sql('PRAGMA table_info(business_schedules)')}
    if 'v0_id' in columns:
        mismatches=conn.exec_driver_sql('''SELECT b.month_id FROM business_schedules b
            JOIN planning_months p ON p.id=b.month_id WHERE b.v0_id IS NOT p.baseline_version_id''').fetchall()
        if mismatches:raise RuntimeError('V0 pointers disagree; preserve backup and resolve explicitly: '+str(mismatches))
        triggers=[r[0] for r in conn.exec_driver_sql("SELECT sql FROM sqlite_master WHERE type='trigger' AND tbl_name='business_schedules'")]
        if any(re.search(r'\bv0_id\b',sql) for sql in triggers):
            raise RuntimeError('A custom trigger uses v0_id; preserve the backup and resolve its canonical source before upgrading.')
        with op.batch_alter_table('business_schedules',recreate='always') as batch:
            batch.drop_column('v0_id')
        for sql in triggers:conn.exec_driver_sql(sql)
    install_guards(conn)


def downgrade():raise RuntimeError('Restore the verified pre-migration backup; do not discard schedule history.')
