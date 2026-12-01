"""Back up SQLite, migrate additively, and verify every legacy table's row digest."""
import hashlib,json,sqlite3
from pathlib import Path
from uuid import uuid4
from alembic.config import Config
from alembic import command
from autoshift5.db import ROOT,DEFAULT_DB,backup,make_engine,initialize


def inventory(path):
    with sqlite3.connect(path) as conn:
        tables=[r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='alembic_version'")]
        return {name:dict(count=conn.execute(f'SELECT count(*) FROM "{name}"').fetchone()[0],digest=hashlib.sha256(repr(conn.execute(f'SELECT * FROM "{name}" ORDER BY rowid').fetchall()).encode()).hexdigest()) for name in tables}


def main():
    with sqlite3.connect(DEFAULT_DB) as conn:
        active=conn.execute("SELECT count(*) FROM solver_runs WHERE status IN ('QUEUED','RUNNING','CANCELLING')").fetchone()[0]
        if active:raise RuntimeError('Wait for active solver jobs before upgrading.')
    path=ROOT/'artifacts'/'backups'/f'before_business_upgrade_{uuid4().hex}.db'
    backup(DEFAULT_DB,path)
    before=inventory(path)
    cfg=Config(str(ROOT/'alembic.ini'));cfg.set_main_option('script_location',str(ROOT/'migrations'));cfg.attributes['db_path']=DEFAULT_DB
    command.upgrade(cfg,'head')
    engine=make_engine(DEFAULT_DB);initialize(engine);engine.dispose()
    after=inventory(DEFAULT_DB)
    assert all(after[k]==v for k,v in before.items()),'Unexpected legacy data changes; retain backup and investigate.'
    report=dict(backup=str(path),legacy_tables_verified=len(before),legacy_data_unchanged=True,new_tables=sorted(set(after)-set(before)))
    destination=ROOT/'artifacts'/'business_upgrade'/'production-migration.json';destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))


if __name__=='__main__': main()
