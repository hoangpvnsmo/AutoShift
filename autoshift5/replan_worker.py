"""Durable REPLAN: cheap resource feasibility, then bounded CASCADE windows."""
from dataclasses import replace
from random import Random
from time import perf_counter
from sqlalchemy import update
from sqlalchemy.orm import sessionmaker
from . import models as m
from .domain import Conflict,now
from .repository import require
from .replan import frames_for,manifest,options_for,inspect
from .replan_objectives import objective_for
from .cascade_model import previous_with
from .cascade import solve_cascade


def _exchanges(objective,ledger,frames,frontier,selected,options,end,emit,cancelled):
    from .year_metrics import YearMetrics,SHIFT
    from .year_balance import ExchangeSearch
    # Fair history stays V1. Preserve the separately captured physical tail for
    # hard checks rather than overlaying the V1 ledger onto that V2 history.
    history=[replace(f,status='ACTUAL',locks=tuple(f.baseline),hard_baseline=frames[0].data.previous) for f in ledger]
    prepared=[replace(f,baseline={k:selected[k] for k in f.baseline}) for f in frames]
    context=YearMetrics(history+prepared,frontier)
    search=ExchangeSearch(context,options,score=objective.exchange_score(context))
    ids=[i for i in context.ids if any(k[0]==i for k in search.modifiable)]
    days=sorted({d for i,d in search.modifiable},reverse=True);rng=Random(2027)
    year_end=perf_counter()+(end-perf_counter())*.6
    for sweep in range(1000):
        if perf_counter()>=year_end or cancelled():break
        values=context.converted.counts(search.codes) if context.converted.enabled else {i:r['work'] for i,r in search.rows.items()}
        weights=context.converted.weights if context.converted.enabled else dict.fromkeys(ids,1)
        order=sorted(ids,key=lambda i:values.get(i,0)/max(1,weights.get(i,1)),reverse=True);accepted=search.accepted
        improved=False
        for i in order:
            for j in reversed(order):
                if perf_counter()>=year_end or cancelled():break
                if i==j:continue
                for d in days:
                    if perf_counter()>=year_end:break
                    a,b=search.codes.get((i,d)),search.codes.get((j,d))
                    if a not in SHIFT or b!='OFF':continue
                    if search.try_exchange(i,j,[d]):improved=True;break
                if improved:break
                if perf_counter()>=year_end:break
            if improved:break
            if perf_counter()>=year_end:break
        if search.accepted==accepted:break
    # Paired transfers keep annual totals while smoothing different months.
    pairs=[(i,j) for i in ids for j in ids if i<j]
    while perf_counter()<end and not cancelled():
        accepted=search.accepted;rng.shuffle(pairs)
        for i,j in pairs:
            if perf_counter()>=end or cancelled():break
            rng.shuffle(days)
            forward=sorted((d for d in days if search.codes.get((i,d)) in SHIFT and search.codes.get((j,d))=='OFF'),key=lambda d:search.monthly[i,context.day_frame[d]]-search.monthly[j,context.day_frame[d]],reverse=True)[:16]
            reverse=sorted((d for d in days if search.codes.get((j,d)) in SHIFT and search.codes.get((i,d))=='OFF'),key=lambda d:search.monthly[j,context.day_frame[d]]-search.monthly[i,context.day_frame[d]],reverse=True)[:16]
            moved=False
            for a in forward:
                for b in reverse:
                    if perf_counter()>=end:break
                    if a.month!=b.month and search.try_exchange(i,j,[a,b]):moved=True;break
                if moved or perf_counter()>=end:break
        if search.accepted==accepted:break
    codes={k:search.codes[k] for k in selected}
    if list(search.key)!=objective.score(codes)[:len(search.key)]:raise ValueError('REPLAN exchange counters do not match independent annual/month scores.')
    inspect(frames,frontier,codes,{'as_of':options.as_of.isoformat(),'effective_date':str(options.allowed_from),'budget':options.budget})
    emit('REPLAN chuyển/đổi ca:',search.accepted,'cải thiện |',search.attempts,'lượt thử')
    return codes


def _window(frames,selected,start,size,quality):
    """Freeze adjacent quality context; operational hard frontier stays separate."""
    end=min(len(frames),start+size)
    indices=range(max(0,start-int(quality)),min(len(frames),end+int(quality)))
    result=[]
    for j in indices:
        f=frames[j];f=replace(f,data=previous_with(f.data,selected))
        if not start<=j<end:
            codes={k:selected[k] for k in f.baseline}
            f=replace(f,baseline=codes,status='ACTUAL',locks=tuple(codes))
        result.append(f)
    return result,min(len(frames),end+int(quality))


def solve_replan(ledger,frames,frontier,original,raw,objective,*,emit=lambda *a:None,cancelled=lambda:False):
    """Use existing linked hard model throughout; never invoke FRESH."""
    start=perf_counter();deadline=start+raw['budget'];attempts=[];selected=None;result=None
    objective.level=0
    # This is a restricted search, not a new business rule. Retaining eligible
    # old SHIFT assignments usually fills a withdrawal without rebuilding a year.
    for preserve,zero in ((True,True),(False,True),(False,False)):
        if cancelled():return None,attempts
        remaining=deadline-perf_counter()
        if remaining<.05:break
        objective.preserve,objective.zero_resources=preserve,zero
        budget=min(remaining,max(.1,raw['budget']*(.15 if zero else .35)))
        emit('REPLAN nguồn lực:', 'giữ ca SHIFT cũ' if preserve else 'mở phạm vi', '| thử 0 tăng nguồn lực' if zero else '| tối ưu công vượt và ADMIN')
        result=solve_cascade(frames,frontier,replace(options_for(raw),budget=budget),minimum_size=len(frames),
            objective_factory=objective,emit=emit,cancelled=cancelled)
        attempts.append(dict(phase='RESOURCES',preserve=preserve,zero_trial=zero,status=result.status,attempts=result.attempts))
        if result.entries:
            selected={k:c for e in result.entries for k,c in e['codes'].items()}
            break
        if not zero and result.status=='INFEASIBLE':return result,attempts
    if selected is None:return result,attempts
    objective.preserve=objective.zero_resources=False
    objective.level=1;objective.reference=dict(selected)
    if deadline-perf_counter()>.5:
        selected=_exchanges(objective,ledger,frames,frontier,selected,options_for(raw),min(deadline,perf_counter()+min(30,raw['budget']*.3)),emit,cancelled)
    # Balance first, including the newly explicit month work/shift objectives.
    # Detailed E01–E06 is built only for the later, smaller quality windows.
    for level,size in ((1,3),(2,1)):
        objective.level=level;objective.reference=dict(selected);objective.seed=dict(selected)
        if deadline-perf_counter()<.2 or cancelled():break
        phase_end=deadline if level==2 else perf_counter()+(deadline-perf_counter())*.75
        starts=list(range(0,len(frames),size))
        for turn,first in enumerate(starts):
            if cancelled():return None,attempts
            remaining=phase_end-perf_counter()
            if remaining<.2:break
            block,next_index=_window(frames,selected,first,size,level==2)
            right=frames[next_index] if next_index<len(frames) else frontier
            if right and next_index<len(frames):
                right=replace(right,baseline={k:selected[k] for k in right.baseline})
            objective.reference=dict(selected);objective.seed=dict(selected)
            objective.start_at=0
            if level==2:
                # Earlier goals remain protected; spend this pass on quality
                # and stability instead of proving the same annual bounds again.
                objective.start_at=2+(2 if objective.converted.enabled else 0)+2*7+4
            before=objective.score(selected)
            budget=remaining/(len(starts)-turn)
            emit('REPLAN', 'cân năm/tháng' if level==1 else 'chất lượng/ổn định', frames[first].data.month,'|',round(budget,2),'giây')
            candidate=solve_cascade(block,right,replace(options_for(raw),budget=budget),minimum_size=len(block),
                objective_factory=objective,emit=emit,cancelled=cancelled)
            attempts.append(dict(phase='BALANCE' if level==1 else 'QUALITY',months=[f.data.month for f in block],status=candidate.status,attempts=candidate.attempts))
            if candidate.entries:
                proposed={**selected,**{k:c for e in candidate.entries for k,c in e['codes'].items()}}
                if objective.score(proposed)<=before:
                    inspect(frames,frontier,proposed,raw)
                    selected=proposed
    objective.level=2;objective.reference=dict(selected);objective._quality_constants={}
    inspect(frames,frontier,selected,raw)
    return selected,attempts


def execute_replan(engine,job_id):
    sessions=sessionmaker(engine,expire_on_commit=False)
    with sessions.begin() as s:
        job=require(s,m.SolverRun,job_id)
        if job.cancel_requested or job.status=='CANCELLED':return
        job.status,job.started_at='RUNNING',now()
        ledger,frames,frontier,original=frames_for(s,job);raw=job.options
        objective=objective_for(s,job,ledger,frames,original)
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
        outcome,attempts=solve_replan(ledger,frames,frontier,original,raw,objective,emit=emit,cancelled=cancelled)
        if cancelled():return
        with sessions.begin() as s:
            s.execute(update(m.State).where(m.State.id==1).values(revision=m.State.revision))
            job=require(s,m.SolverRun,job_id)
            if job.cancel_requested or job.status!='RUNNING':return
            from .input_dependencies import assert_job_current
            assert_job_current(s,job)
            if manifest(s,job.annual_plan_id)!=raw['source_manifest']:raise Conflict('STALE: đầu vào/V0 đã đổi; chạy lại REPLAN.')
            if not isinstance(outcome,dict):
                job.status=outcome.status if outcome else 'UNKNOWN';job.error='Không tìm được phương án REPLAN hợp lệ. '+job.status
            else:
                entries,_=inspect(frames,frontier,outcome,raw)
                job.result=dict(candidates=[{'snapshot_id':e['frame'].snapshot_id,'cells':[[i,str(d),c] for (i,d),c in sorted(e['codes'].items())]} for e in entries],
                    seconds=round(perf_counter()-start,3),proof=dict(global_optimal=False,solver='CASCADE_ROLLING_REPLAN',attempts=attempts,
                    note='Lịch đã kiểm tra hard rules; các tầng UNKNOWN/không chạy chưa có chứng minh tối ưu.'))
                job.status='SUCCEEDED';job.stage='REPLAN: lịch hợp lệ, xem cân bằng tháng/năm và mức tối ưu trước khi xác nhận.'
            job.finished_at=now()
    except Exception as exc:
        with sessions.begin() as s:
            job=require(s,m.SolverRun,job_id)
            if job.cancel_requested:return
            job.status='STALE' if isinstance(exc,Conflict) else 'FAILED';job.error=str(exc);job.finished_at=now()
