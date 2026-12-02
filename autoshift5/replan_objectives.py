"""REPLAN adapter for the existing linked REPAIR model and annual exposure ledger.

No solver here: expressions and independently recounted objective values share
only definitions of exposure. CP execution/cancellation stays in CASCADE.
"""
from collections import defaultdict
from fractions import Fraction
from core.data.calendar_utils import month_days,standard_credit
from core.data.effective_staff import employee_on
from core.validation.credit_checks import target_credit,request_map
from .year_metrics import normalized,weighted_deviation,SHIFT,YearMetrics
from .domain import CODE_ID
from .repair import indicator_difference
from .cascade_model import previous_with
from validator.quality import validate_quality,score_vector
from core.engine.engine_config import STAGES
from core.data.overtime import ConvertedBalance
from datetime import date
from . import models as m
from .schedule_sources import require

METRICS=('total_shifts','work','shift_1','shift_2','shift_3','weekend','holiday')


class ReplanObjective:
    def __init__(self,ledger,frames,original,effective,direct_ids,fair_prefix=None):
        self.ledger=ledger;self.frames=frames;self.original=original;self.effective=effective
        self.direct_ids=set(direct_ids)
        self.fair_prefix=fair_prefix or {}
        self.all_frames=[*ledger,*frames]
        self.known={k:c for f in self.all_frames for k,c in f.baseline.items()}
        self.people={e.id:e for f in self.all_frames for e in f.data.employees}
        self.weights={name:defaultdict(int) for name in METRICS}
        for f in self.all_frames:
            data=f.data;req=request_map(data);standard=standard_credit(data)
            for e in data.employees:
                ratio=Fraction(target_credit(data,e),standard or 1)
                for d in month_days(data.year,data.month):
                    person=employee_on(data,e,d)
                    if person.group!='SHIFT':continue
                    for name in METRICS:
                        if name!='work' and req.get((e.id,d)) in ('CT','DT','BKD','OFF'):continue
                        if name.startswith('shift_') and int(name[-1]) not in person.allowed_shifts:continue
                        if name=='weekend' and d.weekday()<5:continue
                        if name=='holiday' and d not in data.holidays:continue
                        self.weights[name][e.id]+=round(1000*ratio)
        self.weights={name:normalized(dict(values)) for name,values in self.weights.items()}
        self.converted=ConvertedBalance(self.all_frames,fair_prefix=self.fair_prefix)
        if self.converted.enabled:
            for name in METRICS:self.weights[name]=self.converted.adjusted_weights(self.weights[name])
        self.quality_enabled=any(self.active(f,tier) for f in frames for tier in range(1,9))
        self.labels=['OVERTIME','ADMIN']+[name+suffix for name in METRICS for suffix in ('_MAX','_SUM')]+['CHANGES','OTHER_PEOPLE','NEAR_MONTHS']

    def active(self,frame,tier):
        flag=STAGES[tier].flag
        return flag is None or frame.data.rules.get('optimization',{}).get(flag,True)

    def counts(self,flat):
        counts={name:defaultdict(int) for name in METRICS};over=admin=0
        for f in self.all_frames:
            data=f.data
            for e in data.employees:
                work=0;had_shift=False
                for d in month_days(data.year,data.month):
                    code=self.fair_prefix.get((e.id,d),flat.get((e.id,d),f.baseline[e.id,d]));person=employee_on(data,e,d)
                    work+=data.rules['work_credit'][code]
                    if person.group=='ADMIN':admin+=int(code in SHIFT)
                    if person.group!='SHIFT':continue
                    had_shift=True
                    counts['work'][e.id]+=data.rules['work_credit'][code]
                    counts['total_shifts'][e.id]+=int(code in SHIFT)
                    for shift in (1,2,3):counts['shift_'+str(shift)][e.id]+=int(code==str(shift))
                    counts['weekend'][e.id]+=int(code in SHIFT and d.weekday()>=5)
                    counts['holiday'][e.id]+=int(code in SHIFT and d in data.holidays)
                if had_shift:over+=max(0,work-target_credit(data,e))
        return counts,over,admin

    def score(self,flat):
        counts,over,admin=self.counts(flat);out=[over,admin]
        if self.converted.enabled:out.extend(self.converted.score(flat))
        for name in METRICS:out.extend(weighted_deviation(counts[name],self.weights[name]))
        quality=[]
        for f in self.frames:
            codes={k:flat.get(k,c) for k,c in f.baseline.items()}
            quality.append(score_vector(validate_quality(previous_with(f.data,flat),codes,prefs=f.prefs,work_policy=f.work_policy)))
        for tier in range(1,9):
            for column in range(len(quality[0][tier])):
                out.append(sum(q[tier][column] for f,q in zip(self.frames,quality) if self.active(f,tier)))
        changes=[k for k,c in flat.items() if k[1]>=self.effective and c!=self.original.get(k,'OFF')]
        out += [len(changes),len({i for i,d in changes if i not in self.direct_ids}),sum(13-d.month for i,d in changes)]
        return out

    def terms(self,linked):
        counts,over,admin=self.counts({})
        # Replace baseline contributions by CP expressions. Past V1 remains constant.
        for local,f in enumerate(self.frames):
            data=f.data;days=month_days(data.year,data.month);credit=linked.credits[local]
            for e in data.employees:
                active=[d for d in days if employee_on(data,e,d).group=='SHIFT']
                admin_days=[d for d in days if employee_on(data,e,d).group=='ADMIN']
                if active:
                    old=sum(data.rules['work_credit'][self.fair_prefix.get((e.id,d),f.baseline[e.id,d])] for d in days)
                    delta=sum(data.rules['work_credit'][c]-data.rules['work_credit'][f.baseline[k]] for k,c in self.fair_prefix.items() if k[0]==e.id and k in f.baseline)
                    excess=linked.maximum([credit.total[e.id]+delta-target_credit(data,e),0],len(days),'replan_excess_'+str(local)+'_'+str(e.id))
                    over += excess-max(0,old-target_credit(data,e))
                admin+=sum(linked.worked[e.id,d]-int(f.baseline[e.id,d] in SHIFT) for d in admin_days)
                for d in active:
                    if (e.id,d) in self.fair_prefix:continue
                    code=f.baseline[e.id,d];w=linked.worked[e.id,d]
                    counts['total_shifts'][e.id]+=w-int(code in SHIFT)
                    fixed=request_map(data).get((e.id,d))
                    counts['work'][e.id]+=w+int(fixed in ('CT','DT'))-data.rules['work_credit'][code]
                    for shift in (1,2,3):counts['shift_'+str(shift)][e.id]+=linked.x[e.id,d,shift]-int(code==str(shift))
                    if d.weekday()>=5:counts['weekend'][e.id]+=w-int(code in SHIFT)
                    if d in data.holidays:counts['holiday'][e.id]+=w-int(code in SHIFT)
        out=[('OVERTIME',over),('ADMIN',admin)]
        if self.converted.enabled:
            indices=list(range(len(self.ledger),len(self.all_frames)))
            out.extend(self.converted.terms(linked,{},indices))
        for name in METRICS:
            weights=self.weights[name];W=sum(weights.values());total=sum(counts[name][i] for i in weights)
            cap=max(1,W*366*max(1,len(self.people)));dev=[]
            if cap>=2**60:raise ValueError('Trọng số cân bằng quá lớn.')
            for i,w in weights.items():
                value=linked.model.new_int_var(0,cap,f'replan_dev_{name}_{i}')
                linked.model.add_abs_equality(value,W*counts[name][i]-w*total);dev.append(value)
            out.extend([(name+'_MAX',linked.maximum(dev,cap,'replan_max_'+name)),(name+'_SUM',sum(dev))])
        from core.engine.checkpoint import LENGTHS
        for tier in range(1,9):
            for column in range(LENGTHS[tier]):
                out.append((f'QUALITY_{tier}_{column}',sum(q[tier][column] for f,q in zip(self.frames,linked.qualities) if self.active(f,tier))))
        changed={k:indicator_difference(linked.model,v,CODE_ID[self.original.get(k,'OFF')],f'replan_changed_{k}') for k,v in linked.values.items() if k[1]>=self.effective}
        affected=defaultdict(list)
        for (i,d),v in changed.items():
            if i not in self.direct_ids:affected[i].append(v)
        out += [('CHANGES',sum(changed.values())),('OTHER_PEOPLE',sum(linked.maximum(v,1,f'replan_person_{i}') for i,v in affected.items())),
                ('NEAR_MONTHS',sum((13-d.month)*v for (i,d),v in changed.items()))]
        return out

    def report(self,flat):
        counts,over,admin=self.counts(flat)
        converted=self.converted.counts(flat)
        actual={i:dict.fromkeys(METRICS,0) for i in self.people};participation=defaultdict(int)
        for f in self.all_frames:
            for e in f.data.employees:
                for d in month_days(f.data.year,f.data.month):
                    c=self.fair_prefix.get((e.id,d),flat.get((e.id,d),f.baseline[e.id,d]));a=actual[e.id]
                    a['work']+=f.data.rules['work_credit'][c];a['total_shifts']+=int(c in SHIFT)
                    for shift in (1,2,3):a['shift_'+str(shift)]+=int(c==str(shift))
                    a['weekend']+=int(c in SHIFT and d.weekday()>=5);a['holiday']+=int(c in SHIFT and d in f.data.holidays)
                    participation[e.id]+=int(employee_on(f.data,e,d).group=='SHIFT')
        return dict(employees=[dict(employee_id=i,name=e.name,**actual[i],shift_days=participation[i],converted_credit=converted.get(i,0)/self.converted.policy['minutes_per_credit'],
            fairness_counts={name:values[i] for name,values in counts.items()},
            exposure={**{name:self.weights[name].get(i,0) for name in METRICS},'converted_credit':self.converted.weights.get(i,0)}) for i,e in self.people.items()],
            overtime=over,admin=admin,score=self.score(flat),
            converted_minutes=self.converted.counts(flat) if self.converted.enabled else {},
            minutes_per_credit=self.converted.policy['minutes_per_credit'])


def objective_for(s,job,ledger,frames,original):
    fair={}
    for sid in job.snapshots:
        snap=require(s,m.InputSnapshot,sid)
        fair.update({(i,date.fromisoformat(d)):c for i,d,c in snap.payload['_context'].get('fair_prefix',[])})
    return ReplanObjective(ledger,frames,original,date.fromisoformat(job.options['effective_date']),
        [c['employee_id'] for c in job.options['changes']],fair)
