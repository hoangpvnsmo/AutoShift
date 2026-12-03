"""Explicit, audited switch for nonshift-hour checks, preserving immutable snapshots."""
from copy import deepcopy
from sqlalchemy import select
from core.data.calendar_utils import month_days
from . import models as m
from .db import bump,revision,audit
from .domain import Conflict,now
from .repository import load_month, require, codes_for, snapshot
from .version_service import save_version
from .validation import validate_month
from validator.quality import score_vector


def set_work_time_enabled(service,enabled:bool,expected_revision:int,month_ids=None):
    if type(enabled) is not bool:raise ValueError('enabled phải là boolean.')
    with service.sessions.begin() as s:
        if s.scalar(select(m.SolverRun.id).where(m.SolverRun.status.in_(['QUEUED','RUNNING','CANCELLING'])).limit(1)):
            raise Conflict('Đợi Solver hoàn tất trước khi đổi cấu hình kiểm tra.')
        bump(s,expected_revision)
        query=select(m.PlanningMonth).order_by(m.PlanningMonth.id)
        if month_ids is not None:query=query.where(m.PlanningMonth.id.in_(month_ids))
        months=list(s.scalars(query));updated=[];drafts=[]
        for month in months:
            prior=require(s,m.RuleProfile,month.rule_profile_id)
            rules=deepcopy(prior.rules);rules['validate_nonshift_work_time']=enabled
            profile=m.RuleProfile(name=f'Giờ phi ca {month.id} rev {revision(s)}',revision=revision(s),rules=rules,work_policy=prior.work_policy)
            s.add(profile);s.flush();month.rule_profile_id=profile.id
            audit(s,'VALIDATION_RULE_TOGGLE',month.id,dict(rule_id='B_WORK_TIME',enabled=enabled,old_profile_id=prior.id,new_profile_id=profile.id,reason='Bật/tắt riêng giờ phi ca theo yêu cầu người quản lý; giữ nguyên B02/B04.'))
            updated.append(month.id)
            row=s.get(m.BusinessSchedule,month.id)
            if not row or not row.v1_id or row.approved_at:continue
            old=require(s,m.ScheduleVersion,row.v1_id)
            if old.status!='DRAFT':continue
            # Policy-only revalidation creates a new technical revision, never
            # rewrites either assignments or policy of the previous version.
            data,prefs=load_month(s,month.id);codes=codes_for(s,old.id)
            try:report=validate_month(data,codes,prefs,profile.work_policy)
            except ValueError:
                # Changed requests may require a new REPAIR; do not approve or
                # manufacture a valid draft just because a rule was paused.
                continue
            days=month_days(data.year,data.month)
            ids=list(s.scalars(select(m.Request.id).where(m.Request.day.between(days[0],days[-1]),m.Request.status=='APPROVED')))
            snap=snapshot(s,month.id,data=data,prefs=prefs,context={'request_ids':ids,'policy_revalidation_of':old.id})
            v=save_version(s,month.id,snap,codes,report.to_dict(),source='POLICY_REVALIDATION',parent=old.id,
                scores=score_vector(report),proof={'status':'POLICY_REVALIDATED','solver_rerun':False,'source_version_id':old.id,'B_WORK_TIME_enabled':enabled})
            row.v1_id=v.id;row.updated_at=now();drafts.append(v.id)
            audit(s,'POLICY_REVALIDATED_DRAFT',v.id,dict(source_version_id=old.id,assignments_changed=0))
        return dict(revision=revision(s),enabled=enabled,months=updated,revalidated_drafts=drafts)


if __name__=='__main__':
    import argparse,json
    from .db import make_engine,DEFAULT_DB,ROOT,backup
    from .services import Service
    from uuid import uuid4
    parser=argparse.ArgumentParser(description='Bật/tắt riêng B_WORK_TIME; lưu audit và giữ snapshot cũ.')
    parser.add_argument('--work-time',choices=['on','off'],required=True)
    parser.add_argument('--db',default=DEFAULT_DB)
    parser.add_argument('--month-id',type=int,action='append')
    args=parser.parse_args()
    path=ROOT/'artifacts'/'backups'/f'before_work_time_toggle_{uuid4().hex}.db';backup(args.db,path)
    engine=make_engine(args.db);service=Service(engine)
    result=set_work_time_enabled(service,args.work_time=='on',service.state()['revision'],args.month_id)
    result['backup']=str(path);print(json.dumps(result));engine.dispose()
