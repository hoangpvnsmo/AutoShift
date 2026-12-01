from pathlib import Path
from contextlib import contextmanager
from contextlib import closing
import sqlite3
from sqlalchemy import create_engine, event, select, update
from sqlalchemy.orm import sessionmaker
from .models import Base, State, WorkCode, ShiftType, AuditLog
from .domain import CODES, Conflict, canonical

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / 'data' / 'autoshift.db'


def make_engine(path=DEFAULT_DB):
    path = Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine('sqlite:///' + path.as_posix(), connect_args={'check_same_thread': False, 'timeout': 15}, json_serializer=canonical)
    @event.listens_for(engine, 'connect')
    def connect(dbapi, _):
        dbapi.isolation_level = None
        cur = dbapi.cursor()
        cur.execute('PRAGMA foreign_keys=ON')
        cur.execute('PRAGMA journal_mode=WAL')
        cur.execute('PRAGMA busy_timeout=15000')
        cur.close()
    @event.listens_for(engine, 'begin')
    def begin(conn):
        conn.exec_driver_sql('BEGIN')
    return engine


def initialize(engine):
    """Alembic owns production DDL; this also supports isolated test databases."""
    Base.metadata.create_all(engine)
    with engine.begin() as conn:
        install_guards(conn)
    with sessionmaker(engine).begin() as s:
        if s.get(State, 1) is None:
            s.add(State(id=1, revision=1))
        for c in CODES:
            if s.get(WorkCode, c) is None:
                s.add(WorkCode(code=c, credit=int(c not in ('OFF', 'BKD'))))
        s.flush()
        for c, name in [('1', 'Ca đêm'), ('2', 'Ca sáng'), ('3', 'Ca chiều')]:
            if s.get(ShiftType, c) is None:
                s.add(ShiftType(code=c, name=name))


def install_guards(conn):
    if conn.exec_driver_sql("SELECT 1 FROM sqlite_master WHERE type='table' AND name='overtime_revisions'").scalar():
        for action in ('UPDATE','DELETE'):
            conn.exec_driver_sql(f"CREATE TRIGGER IF NOT EXISTS protect_overtime_revision_{action.lower()} BEFORE {action} ON overtime_revisions BEGIN SELECT RAISE(ABORT, 'immutable overtime history'); END")
        conn.exec_driver_sql("CREATE TRIGGER IF NOT EXISTS protect_overtime_delete BEFORE DELETE ON overtime_entries BEGIN SELECT RAISE(ABORT, 'cancel overtime instead of deleting history'); END")
    if conn.exec_driver_sql("SELECT 1 FROM sqlite_master WHERE type='table' AND name='annual_revisions'").scalar():
        for action in ('UPDATE','DELETE'):
            conn.exec_driver_sql(f"CREATE TRIGGER IF NOT EXISTS protect_annual_revision_{action.lower()} BEFORE {action} ON annual_revisions BEGIN SELECT RAISE(ABORT, 'immutable annual revision'); END")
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
    if conn.exec_driver_sql("SELECT 1 FROM sqlite_master WHERE type='table' AND name='v1_reopens'").scalar():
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
    for action in ('UPDATE','DELETE'):
        conn.exec_driver_sql(f"CREATE TRIGGER IF NOT EXISTS protect_swap_log_{action.lower()} BEFORE {action} ON swap_logs BEGIN SELECT RAISE(ABORT, 'immutable swap audit'); END")
        conn.exec_driver_sql(f"CREATE TRIGGER IF NOT EXISTS protect_v1_publication_{action.lower()} BEFORE {action} ON v1_publications BEGIN SELECT RAISE(ABORT, 'immutable provisional release'); END")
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


def revision(s) -> int:
    return s.get(State, 1).revision


def bump(s, expected=None) -> int:
    old = revision(s)
    if expected is not None and old != expected:
        raise Conflict(f'Dữ liệu đã đổi: revision {old}, yêu cầu {expected}. Tải lại trước khi lưu.')
    count = s.execute(update(State).where(State.id == 1, State.revision == old).values(revision=old+1)).rowcount
    if count != 1:
        raise Conflict('Dữ liệu vừa được thay đổi bởi thao tác khác.')
    return old+1


def audit(s, action, entity, payload):
    s.add(AuditLog(action=action, entity_id=str(entity), payload=payload))


def backup(source, destination):
    """SQLite online backup includes WAL, unlike copying a live .db file."""
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(source)) as src, closing(sqlite3.connect(destination)) as dst:
        src.backup(dst)
