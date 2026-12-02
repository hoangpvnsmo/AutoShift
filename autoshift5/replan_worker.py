"""Durable REPLAN job using the existing warm-started CASCADE solver."""
from datetime import date,datetime
from core.data.calendar_utils import month_days
from time import perf_counter
from sqlalchemy import update
from sqlalchemy.orm import sessionmaker
from . import models as m
from .db import revision
from .domain import Conflict,now
from .repository import require
from .replan import frames_for,manifest,options_for,inspect
from .replan_objectives import ReplanObjective,objective_for
from .repair import RepairOptions
from .repair import repair_schedule
from .cascade_model import previous_with
from dataclasses import replace
from .cascade import solve_cascade,inspect_candidate


def execute_replan(engine,job_id):
    sessions=sessionmaker(engine,expire_on_commit=False)
    with sessions.begin() as s:
        job=require(s,m.SolverRun,job_id)
        if job.cancel_requested or job.status=='CANCELLED':return
        job.status,job.started_at='RUNNING',now()
        ledger,frames,frontier,original=frames_for(s,job)
        raw=job.options;expected=job.revision
    def cancelled():
        with sessions() as s:
            j=require(s,m.SolverRun,job_id)
            return j.cancel_requested or j.status!='RUNNING'
    def emit(*parts):
        with sessions.begin() as s:
            j=require(s,m.SolverRun,job_id);line=' '.join(map(str,parts))
            j.log=(j.log+'\n'+line)[-200000:];j.stage=line[:150]
    start=perf_counter()
    try:
        with sessions() as s:objective=objective_for(s,require(s,m.SolverRun,job_id),ledger,frames,original)
        # Reuse monthly REPAIR for a cheap feasible warm start before linked
        # annual objectives; the V0 references used to measure changes stay intact.
        warm={}
        warm_deadline=start+raw['budget']*.20
        for j,f in enumerate(frames):
            if cancelled():return
            remaining=warm_deadline-perf_counter()
            if remaining<.05:break
            data=previous_with(f.data,warm)
            try:
                from .validation import validate_month
                validate_month(data,f.baseline,f.prefs,f.work_policy)
                warm.update(f.baseline);continue
            except ValueError:pass
            emit('REPLAN warm REPAIR',f.data.month)
            try:
                result=repair_schedule(data,f.baseline,options=replace(options_for(raw),budget=max(.05,remaining/(len(frames)-j)),
                    disabled_layers=tuple('R'+str(k) for k in range(2,9))),locks=f.locks,
                    direct_cells={(c['employee_id'],d) for c in raw['changes'] for d in month_days(data.year,data.month) if d>=date.fromisoformat(raw['effective_date'])},
                    prefs=f.prefs,work_policy=f.work_policy,cancelled=cancelled,emit=emit)
            except ValueError as exc:
                emit('Warm REPAIR bỏ qua:',str(exc));break
            if result.codes is None:break
            warm.update(result.codes)
        if len(warm)==sum(len(f.baseline) for f in frames):
            try:inspect(frames,frontier,warm,raw);objective.seed=warm
            except ValueError:pass
        if getattr(objective,'seed',None) and raw['budget']>=15 and not objective.fair_prefix:
            from .year_balance import balance_year
            prepared=[replace(f,baseline={k:warm[k] for k in f.baseline}) for f in frames]
            # Include V1 history as locked frames in Year Balance; never its V2.
            history=[replace(f,status='ACTUAL',locks=tuple(f.baseline)) for f in ledger]
            emit('REPLAN: Year Balance với sổ V1 và thời gian tham gia SHIFT')
            try:
                balanced=balance_year(history+prepared,frontier,replace(options_for(raw),budget=min(raw['budget']*.30,max(.05,raw['budget']-(perf_counter()-start)))),
                    emit=emit,cancelled=cancelled)
                if balanced.entries:
                    candidate={k:c for e in balanced.entries for k,c in e['codes'].items() if k in warm}
                    inspect(frames,frontier,candidate,raw)
                    if objective.score(candidate)<objective.score(warm):objective.seed=candidate
            except ValueError as exc:emit('Year Balance giữ nghiệm REPAIR:',str(exc))
        remaining=max(.05,raw['budget']-(perf_counter()-start))
        result=solve_cascade(frames,frontier,replace(options_for(raw),budget=remaining),minimum_size=len(frames),
            objective_factory=objective,emit=emit,cancelled=cancelled)
        if cancelled():return
        with sessions.begin() as s:
            s.execute(update(m.State).where(m.State.id==1).values(revision=m.State.revision))
            job=require(s,m.SolverRun,job_id)
            if job.cancel_requested or job.status!='RUNNING':return
            from .input_dependencies import assert_job_current
            assert_job_current(s,job)
            if manifest(s,job.annual_plan_id)!=raw['source_manifest']:
                raise Conflict('STALE: đầu vào/V0 đã đổi; không giữ phương án REPLAN cũ.')
            if not result.entries:
                job.status=result.status;job.error='Không tìm được phương án REPLAN hợp lệ. '+result.status
            else:
                flat={k:c for e in result.entries for k,c in e['codes'].items()}
                inspect(frames,frontier,flat,raw)
                # Transient codes, no official revision and no new employee master yet.
                # Acceptance replaces these with version references, without duplicate grids.
                job.result=dict(candidates=[{'snapshot_id':e['frame'].snapshot_id,
                    'cells':[[i,str(d),c] for (i,d),c in sorted(e['codes'].items())]} for e in result.entries],
                    seconds=round(perf_counter()-start,3),proof={'global_optimal':False,'solver':'CASCADE_LINKED_WARM_START'})
                job.status='SUCCEEDED';job.stage='REPLAN hoàn tất: bản thử, chờ xác nhận V0.'
            job.finished_at=now()
    except Exception as exc:
        with sessions.begin() as s:
            job=require(s,m.SolverRun,job_id)
            if job.cancel_requested:return
            job.status='STALE' if isinstance(exc,Conflict) else 'FAILED'
            job.error=str(exc);job.finished_at=now()
