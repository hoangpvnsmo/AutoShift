"""One backed-up, verified path for SQLite upgrades; no destructive downgrade."""
import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from .db import ROOT,backup,make_engine,initialize


def inventory(path, projection=None):
    with closing(sqlite3.connect(path)) as conn:
        names=[r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='alembic_version'")]
        result={}
        for name in names:
            columns=projection.get(name) if projection else None
            columns=columns or [r[1] for r in conn.execute(f'PRAGMA table_info("{name}")')]
            rows=conn.execute('SELECT '+','.join('"'+c+'"' for c in columns)+f' FROM "{name}" ORDER BY rowid').fetchall()
            result[name]=dict(columns=columns,count=len(rows),digest=hashlib.sha256(repr(rows).encode()).hexdigest())
        return result


def upgrade_database(path, *, backup_directory=None):
    path=Path(path).resolve();cfg=Config(str(ROOT/'alembic.ini'))
    cfg.set_main_option('script_location',str(ROOT/'migrations'));cfg.attributes['db_path']=path
    head=ScriptDirectory.from_config(cfg).get_current_head();previous=None;backup_path=None;before={}
    if path.is_file() and path.stat().st_size:
        with closing(sqlite3.connect(path)) as conn:
            tables={r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if 'alembic_version' in tables:previous=conn.execute('SELECT version_num FROM alembic_version').fetchone()
            if 'solver_runs' in tables and conn.execute("SELECT count(*) FROM solver_runs WHERE status IN ('QUEUED','RUNNING','CANCELLING')").fetchone()[0]:
                raise RuntimeError('Wait for active solver jobs before database maintenance.')
        if previous!=(head,):
            backup_path=Path(backup_directory or ROOT/'artifacts'/'backups')/f'before_migrate_{uuid4().hex}.db'
            backup(path,backup_path);before=inventory(backup_path)
    try:
        command.upgrade(cfg,'head')
        engine=make_engine(path)
        try:initialize(engine)
        finally:engine.dispose()
        after=inventory(path);projection={};removed=[]
        for name,info in before.items():
            if name not in after:raise RuntimeError('Upgrade removed a table: '+name)
            absent=set(info['columns'])-set(after[name]['columns'])
            if absent and (name!='business_schedules' or absent!={'v0_id'}):
                raise RuntimeError('Unexpected removed columns: '+name+' '+str(absent))
            removed.extend(name+'.'+c for c in sorted(absent))
            projection[name]=[c for c in info['columns'] if c in after[name]['columns']]
        if before:
            original=inventory(backup_path,projection);current=inventory(path,projection)
            for name in before:
                if original[name]==current[name]:continue
                if name in ('input_state','work_codes','shift_types') and not original[name]['count']:continue
                raise RuntimeError('Legacy rows changed unexpectedly: '+name)
        with closing(sqlite3.connect(path)) as conn:
            integrity=conn.execute('PRAGMA integrity_check').fetchone()[0]
            foreign_keys=conn.execute('PRAGMA foreign_key_check').fetchall()
            if integrity!='ok' or foreign_keys:raise RuntimeError('Database integrity check failed: '+str((integrity,foreign_keys)))
        return dict(backup=str(backup_path) if backup_path else None,previous=previous[0] if previous else None,
            schema=head,legacy_tables_verified=len(before),legacy_data_unchanged=True,
            removed_derived_columns=removed,new_tables=sorted(set(after)-set(before)),integrity=integrity,foreign_key_violations=foreign_keys)
    except Exception as exc:
        raise RuntimeError(f'Upgrade failed; retain backup {backup_path}: {exc}') from exc
