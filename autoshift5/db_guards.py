"""SQLite integrity and immutable-history guards, also safe at old migration heads."""


def install_guards(conn):
    tables={r[0] for r in conn.exec_driver_sql("SELECT name FROM sqlite_master WHERE type='table'")}
    if 'overtime_revisions' in tables:
        for action in ('UPDATE','DELETE'):
            conn.exec_driver_sql(f"CREATE TRIGGER IF NOT EXISTS protect_overtime_revision_{action.lower()} BEFORE {action} ON overtime_revisions BEGIN SELECT RAISE(ABORT, 'immutable overtime history'); END")
        conn.exec_driver_sql("CREATE TRIGGER IF NOT EXISTS protect_overtime_delete BEFORE DELETE ON overtime_entries BEGIN SELECT RAISE(ABORT, 'cancel overtime instead of deleting history'); END")
    if 'annual_revisions' in tables:
        for action in ('UPDATE','DELETE'):
            conn.exec_driver_sql(f"CREATE TRIGGER IF NOT EXISTS protect_annual_revision_{action.lower()} BEFORE {action} ON annual_revisions BEGIN SELECT RAISE(ABORT, 'immutable annual revision'); END")
    if 'business_schedules' in tables:
        conn.exec_driver_sql('DROP TRIGGER IF EXISTS business_approval_immutable')
        conn.exec_driver_sql("""CREATE TRIGGER business_approval_immutable BEFORE UPDATE ON business_schedules
            WHEN OLD.approved_at IS NOT NULL AND (NEW.v1_id IS NOT OLD.v1_id OR NEW.approved_at IS NOT OLD.approved_at OR NEW.approved_by IS NOT OLD.approved_by)
            AND NOT (NEW.approved_at IS NULL AND NEW.approved_by IS NULL AND NEW.revision=OLD.revision+1
              AND EXISTS (SELECT 1 FROM v1_reopens r WHERE r.month_id=OLD.month_id
                AND r.source_version_id=OLD.v1_id AND r.draft_version_id=NEW.v1_id
                AND r.source_approved_at=OLD.approved_at AND r.source_approved_by=OLD.approved_by
                AND r.old_operational_revision=OLD.revision AND r.finalized_at IS NULL))
            BEGIN SELECT RAISE(ABORT, 'approved V1 is immutable'); END""")
    # The table is added in migration 0005; earlier migrations also install guards.
    if 'v1_reopens' in tables:
        conn.exec_driver_sql('CREATE UNIQUE INDEX IF NOT EXISTS one_open_v1_recovery ON v1_reopens(month_id) WHERE finalized_at IS NULL')
        conn.exec_driver_sql("CREATE TRIGGER IF NOT EXISTS protect_v1_reopen_delete BEFORE DELETE ON v1_reopens BEGIN SELECT RAISE(ABORT, 'immutable recovery history'); END")
        conn.exec_driver_sql("""CREATE TRIGGER IF NOT EXISTS protect_v1_reopen_update BEFORE UPDATE ON v1_reopens
          WHEN OLD.finalized_at IS NOT NULL OR NEW.id IS NOT OLD.id OR NEW.month_id IS NOT OLD.month_id
            OR NEW.source_version_id IS NOT OLD.source_version_id OR NEW.draft_version_id IS NOT OLD.draft_version_id
            OR NEW.source_approved_at IS NOT OLD.source_approved_at OR NEW.source_approved_by IS NOT OLD.source_approved_by
            OR NEW.old_operational_revision IS NOT OLD.old_operational_revision
            OR NEW.operational_snapshot IS NOT OLD.operational_snapshot OR NEW.created_at IS NOT OLD.created_at
            OR NEW.finalized_at IS NULL OR NEW.finalized_version_id IS NULL
          BEGIN SELECT RAISE(ABORT, 'immutable recovery history'); END""")
    for table in ('swap_logs','v1_publications'):
        if table not in tables:continue
        for action in ('UPDATE','DELETE'):
            conn.exec_driver_sql(f"CREATE TRIGGER IF NOT EXISTS protect_{table}_{action.lower()} BEFORE {action} ON {table} BEGIN SELECT RAISE(ABORT, 'immutable business audit'); END")
    for table in ('schedule_assignments', 'input_snapshots', 'rule_profiles', 'schedule_changes'):
        for action in ('UPDATE', 'DELETE'):
            conn.exec_driver_sql(f"CREATE TRIGGER IF NOT EXISTS protect_{table}_{action.lower()} BEFORE {action} ON {table} BEGIN SELECT RAISE(ABORT, 'immutable history'); END")
    conn.exec_driver_sql("""CREATE TRIGGER IF NOT EXISTS protect_confirmed_versions BEFORE UPDATE ON schedule_versions
        WHEN OLD.status IN ('PLANNED','PUBLISHED','ACTUAL')
        BEGIN SELECT RAISE(ABORT, 'confirmed version is immutable; create a child'); END""")
    conn.exec_driver_sql("CREATE TRIGGER IF NOT EXISTS protect_version_delete BEFORE DELETE ON schedule_versions BEGIN SELECT RAISE(ABORT, 'immutable history'); END")
    conn.exec_driver_sql("""CREATE TRIGGER IF NOT EXISTS protect_confirmed_assignment_insert BEFORE INSERT ON schedule_assignments
        WHEN (SELECT status FROM schedule_versions WHERE id=NEW.version_id) != 'DRAFT'
        BEGIN SELECT RAISE(ABORT, 'confirmed assignments are immutable'); END""")
    for table,column,owner in (
        ('planning_months','baseline_version_id','id'),
        ('planning_months','current_version_id','id'),
        ('business_schedules','v1_id','month_id'),
        ('schedule_versions','parent_version_id','month_id'),
        ('schedule_versions','annual_baseline_id','month_id')):
        if table not in tables:continue
        for action in ('INSERT','UPDATE'):
            conn.exec_driver_sql(f'''CREATE TRIGGER IF NOT EXISTS same_month_{table}_{column}_{action.lower()}
                BEFORE {action} ON {table} WHEN NEW.{column} IS NOT NULL
                AND (SELECT month_id FROM schedule_versions WHERE id=NEW.{column}) IS NOT NEW.{owner}
                BEGIN SELECT RAISE(ABORT, 'schedule reference belongs to another month'); END''')
    for action in ('INSERT','UPDATE'):
        conn.exec_driver_sql(f'''CREATE TRIGGER IF NOT EXISTS same_month_snapshot_{action.lower()}
            BEFORE {action} ON schedule_versions
            WHEN (SELECT month_id FROM input_snapshots WHERE id=NEW.snapshot_id) IS NOT NEW.month_id
            BEGIN SELECT RAISE(ABORT, 'input snapshot belongs to another month'); END''')
        if 'admin_support_exceptions' in tables:
            conn.exec_driver_sql(f'''CREATE TRIGGER IF NOT EXISTS admin_support_no_conflict_{action.lower()}
                BEFORE {action} ON admin_support_exceptions
                WHEN EXISTS (SELECT 1 FROM admin_support_exceptions e WHERE e.employee_id=NEW.employee_id
                    AND e.id IS NOT NEW.id AND e.allowed!=NEW.allowed
                    AND e.valid_from<=NEW.valid_until AND NEW.valid_from<=e.valid_until)
                BEGIN SELECT RAISE(ABORT, 'conflicting ADMIN support intervals'); END''')
