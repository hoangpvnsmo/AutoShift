"""YEAR BALANCE adapter: V1 ledger constants, V0 variables, V2 hard frontier only.

Uses the existing annual CP expressions and CASCADE's solver loop. No new engine.
"""
from dataclasses import replace
from time import perf_counter
from fractions import Fraction
from core.data.calendar_utils import month_days
from .cascade import solve_cascade,inspect_candidate,CascadeResult
from .cascade_model import previous_with
from .year_metrics import YearMetrics
from .year_balance_cp import add_terms
from .validation import validate_month,repair_metrics


class AnnualObjective:
    quality_enabled=False
    def __init__(self,context,codes,indices,seed):
        self.context,self.codes,self.indices,self.seed=context,codes,indices,seed
    def terms(self,linked):return add_terms(linked,self.context,self.codes,self.indices)
    def score(self,flat):return self.context.report({**self.codes,**flat})['score']


def balance_converted_year(frames,frontier,options,*,window_months=3,emit,cancelled):
    start=perf_counter();deadline=start+options.budget
    prepared=[];blocks=[];block=[]
    for j,f in enumerate(frames):
        extra={k for k in f.baseline if (options.allowed_from and k[1]<options.allowed_from)
            or (options.allowed_until and k[1]>options.allowed_until) or f.status in ('ACTUAL','PUBLISHED')}
        f=replace(f,locks=tuple(set(f.locks)|extra));prepared.append(f)
        mutable=any(k not in set(f.locks) for k in f.baseline)
        if mutable:block.append(j)
        elif block:blocks.append(block);block=[]
    if block:blocks.append(block)
    size=max(1,window_months)
    blocks=[part[j:j+size] for part in blocks for j in range(0,len(part),size)]
    frames=prepared;ctx=YearMetrics(frames,frontier);selected=dict(ctx.original);before=ctx.report(selected);attempts=[];validated={};checked_boundaries={}
    for number,indices in enumerate(blocks):
        if cancelled():return CascadeResult(status='CANCELLED')
        # Only newly optimized months replace physical history. Frozen V1
        # ledger months must never overwrite the captured V2 hard-rule tail.
        physical={k:c for e in validated.values() for k,c in e['codes'].items()}
        block=[replace(frames[j],data=previous_with(frames[j].data,physical)) for j in indices]
        right=frames[indices[-1]+1] if indices[-1]+1<len(frames) else frontier
        if right:right=replace(right,baseline=right.hard_baseline or right.baseline)
        end=min(deadline,perf_counter()+max(.05,(deadline-perf_counter())/(len(blocks)-number)))
        # Find cheap bounded transfers before handing a feasible hint to CP.
        greedy_end=min(end,perf_counter()+max(.05,(end-perf_counter())*.3))
        while perf_counter()<greedy_end and not cancelled():
            loads=ctx.converted.counts(selected);ids=list(ctx.converted.weights)
            donors=sorted(ids,key=lambda i:Fraction(loads[i],ctx.converted.weights[i]),reverse=True)
            receivers=list(reversed(donors));found=False;point=ctx.report(selected)['score']
            for f in block:
                available={e.id for e in f.data.employees}
                for i in donors:
                    if i not in available:continue
                    for j in receivers:
                        if j==i or j not in available:continue
                        for day in month_days(f.data.year,f.data.month):
                            if perf_counter()>=greedy_end:break
                            if selected[i,day] not in ('1','2','3') or selected[j,day]!='OFF':continue
                            proposed={**selected,(i,day):'OFF',(j,day):selected[i,day]}
                            if options.max_changes is not None and sum(c!=ctx.original[k] for k,c in proposed.items())>options.max_changes:continue
                            if ctx.report(proposed)['score']>=point:continue
                            if sum(ctx.counts(proposed)[2])<ctx.full_floor:continue
                            try:inspect_candidate(block,right,{k:proposed[k] for b in block for k in b.baseline},options)
                            except ValueError:continue
                            selected=proposed;found=True;break
                        if found or perf_counter()>=greedy_end:break
                    if found or perf_counter()>=greedy_end:break
                if found or perf_counter()>=greedy_end:break
            if not found:break
        seed={k:selected[k] for f in block for k in f.baseline}
        objective=AnnualObjective(ctx,dict(selected),indices,seed)
        result=solve_cascade(block,right,replace(options,budget=max(.05,end-perf_counter())),
            minimum_size=len(block),objective_factory=objective,emit=emit,cancelled=cancelled)
        if result.status=='CANCELLED':return result
        if result.entries:
            candidate={**selected,**{k:c for e in result.entries for k,c in e['codes'].items()}}
            if ctx.report(candidate)['score']<=ctx.report(selected)['score']:selected=candidate
        # Recheck the retained incumbent against physical frontiers, not V1 ledger tails.
        entries,bounds,_=inspect_candidate(block,right,{k:selected[k] for f in block for k in f.baseline},options)
        for boundary in bounds:checked_boundaries[boundary['left'],boundary['right']]=boundary
        for e in entries:validated[e['frame'].month_id]=e
        attempts.extend(result.attempts)
    entries=[]
    for f in frames:
        if f.month_id in validated:entries.append(validated[f.month_id]);continue
        report=validate_month(f.data,f.baseline,f.prefs,f.work_policy)
        metrics,_=repair_metrics(f.data,f.baseline,f.baseline,as_of=options.as_of,prefs=f.prefs,work_policy=f.work_policy)
        from validator.quality import score_vector
        entries.append(dict(frame=f,data=f.data,codes=f.baseline,report=report,metrics=metrics,quality=[list(v) for v in score_vector(report)]))
    after=ctx.report(selected)
    if after['score']>before['score']:raise ValueError('Cân công quy đổi làm xấu vector năm.')
    changed=sum(c!=ctx.original[k] for k,c in selected.items())
    boundaries=[]
    for left,right in zip(entries,entries[1:]):
        a=f"{left['data'].year}-{left['data'].month:02d}";b=f"{right['data'].year}-{right['data'].month:02d}"
        known=checked_boundaries.get((a,b))
        if known:boundaries.append(known)
        elif right['frame'].month_id in validated:
            boundaries.append(dict(left=a,right=b,errors=len(right['report'].errors),hard_pending=list(right['report'].hard_pending),verdict='VALIDATED_CAPTURED_OPERATIONAL_HISTORY'))
        else:boundaries.append(dict(left=a,right=b,errors=None,hard_pending=[],verdict='FROZEN_OFFICIAL_CONTEXT',note='Không ghép lịch V1 cũ thay điều kiện biên V2.'))
    return CascadeResult(status='FEASIBLE',entries=entries,boundaries=boundaries,metrics=dict(changed_cells=changed,changed_months=sum(bool(e['metrics']['changed_cells']) for e in entries),annual_balance=dict(before=before,after=after)),
        proof=dict(status='FEASIBLE_CONVERTED_YEAR',annual_global_optimal=False,r1_global_optimal=False,seconds=round(perf_counter()-start,3),policy='Công vượt cơ bản → ADMIN → công quy đổi năm → nghĩa vụ trực còn lại → nghỉ → ổn định.'),attempts=attempts)
