"""Read-only relational, JSON-reference, snapshot and grid integrity checks."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select
from sqlalchemy.orm import Session
from autoshift5 import models as m
from autoshift5.db import make_engine
from autoshift5.domain import digest,deserialize,CODES
from autoshift5.schedule_sources import version_frames
from core.data.calendar_utils import month_days


def inspect(engine):
    errors=[]
    with engine.connect() as conn:
        integrity=conn.exec_driver_sql('PRAGMA integrity_check').scalars().all()
        foreign_keys=[list(row) for row in conn.exec_driver_sql('PRAGMA foreign_key_check')]
        counts={name:conn.exec_driver_sql('SELECT COUNT(*) FROM "'+name+'"').scalar() for name in m.Base.metadata.tables}
    with Session(engine) as session:
        snapshots={row.id:row for row in session.scalars(select(m.InputSnapshot))}
        versions={row.id:row for row in session.scalars(select(m.ScheduleVersion))}
        loaded=version_frames(session,versions)
        for sid,snap in snapshots.items():
            if digest(snap.payload)!=snap.digest:errors.append(dict(kind='snapshot_digest',id=sid))
        for vid,(version,snap,codes) in loaded.items():
            data,_=deserialize(snap.payload)
            expected={(e.id,day) for e in data.employees for day in month_days(data.year,data.month)}
            if set(codes)!=expected or set(codes.values())-set(CODES):errors.append(dict(kind='version_grid',id=vid))
            if snap.month_id!=version.month_id:errors.append(dict(kind='snapshot_month',id=vid))
            for parent_id in (version.parent_version_id,version.annual_baseline_id):
                if parent_id and (parent_id not in versions or versions[parent_id].month_id!=version.month_id):errors.append(dict(kind='version_parent',id=vid))
        for revision in session.scalars(select(m.AnnualRevision)):
            for mid,vid in revision.versions.items():
                if vid not in versions or versions[vid].month_id!=int(mid):errors.append(dict(kind='annual_revision_reference',id=revision.id,month_id=mid))
        for job in session.scalars(select(m.SolverRun)):
            for sid in job.snapshots:
                if sid not in snapshots:errors.append(dict(kind='job_snapshot',id=job.id,snapshot_id=sid))
            for vid in (job.result or {}).get('version_ids',[]):
                if vid not in versions:errors.append(dict(kind='job_result',id=job.id,version_id=vid))
        for month in session.scalars(select(m.PlanningMonth)):
            for vid in (month.current_version_id,month.baseline_version_id):
                if vid and (vid not in versions or versions[vid].month_id!=month.id):errors.append(dict(kind='month_pointer',id=month.id))
        for row in session.scalars(select(m.BusinessSchedule)):
            if row.v1_id and (row.v1_id not in versions or versions[row.v1_id].month_id!=row.month_id):errors.append(dict(kind='v1_pointer',id=row.month_id))
            if row.approved_at and not row.v1_id:errors.append(dict(kind='approval_without_v1',id=row.month_id))
    return dict(ok=integrity==['ok'] and not foreign_keys and not errors,integrity=integrity,foreign_keys=foreign_keys,errors=errors,counts=counts)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--db',type=Path,required=True);parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if not args.db.is_file():raise SystemExit('Database does not exist; no empty database was created.')
    engine=make_engine(args.db)
    try:result=inspect(engine)
    finally:engine.dispose()
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')
    print(json.dumps(result,ensure_ascii=False));return not result['ok']


if __name__=='__main__':raise SystemExit(main())
