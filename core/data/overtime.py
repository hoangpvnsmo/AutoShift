"""Exact integer-minute credit definitions shared by solvers and reports."""
from collections import defaultdict
from datetime import date
from fractions import Fraction
from functools import reduce
from math import gcd,lcm
from core.data.calendar_utils import month_days,standard_credit
from core.data.effective_staff import employee_on
from core.validation.credit_checks import target_credit,request_map

DEFAULT_POLICY={'enabled':False,'minutes_per_credit':480,'shift_minutes':{'1':45,'2':30,'3':30}}
SHIFT={'1','2','3'}


def policy(data):
    return data.rules.get('overtime',{}).get('policy',DEFAULT_POLICY)


def enabled(data):return policy(data)['enabled']


def entries(data):return data.rules.get('overtime',{}).get('entries',[]) if enabled(data) else []


def cell_minutes(data,code,p=None):
    p=p or policy(data)
    return data.rules['work_credit'][code]*p['minutes_per_credit']+(p['shift_minutes'].get(code,0) if p['enabled'] else 0)


def normalized(values):
    denominator=lcm(*(v.denominator for v in values.values())) if values else 1
    ints={i:int(v*denominator) for i,v in values.items()};divisor=reduce(gcd,ints.values(),0) or 1
    return {i:v//divisor for i,v in ints.items()}


def duty_weights(weights,work_weights,converted,manual,fixed=None):
    """Adjust comparative duty shares, never staffing demand or standard credit."""
    fixed=fixed or {};W=sum(work_weights.values());C=sum(converted.values())
    shares={i:max(0,w*C-W*(manual.get(i,0)+fixed.get(i,0))) for i,w in work_weights.items()}
    return normalized({i:Fraction(w*shares.get(i,0),max(1,work_weights.get(i,0))) for i,w in weights.items()})


class ConvertedBalance:
    """One annual ledger; manual entries are deduplicated by immutable entry ID."""
    def __init__(self,frames,*,fair_prefix=None):
        self.frames=list(frames);self.fair_prefix=fair_prefix or {}
        self.policy=next((policy(f.data) for f in frames if enabled(f.data)),policy(frames[0].data) if frames else DEFAULT_POLICY)
        self.enabled=self.policy['enabled'];self.weights=defaultdict(int);self.manual=defaultdict(int);self.fixed=defaultdict(int)
        self.people={e.id:e for f in frames for e in f.data.employees};seen=set()
        years={f.data.year for f in frames}
        for f in frames:
            data=f.data;days=month_days(data.year,data.month);req=request_map(data);standard=standard_credit(data)
            for e in data.employees:
                active=[d for d in days if employee_on(data,e,d).group=='SHIFT']
                self.weights[e.id]+=Fraction(len(active)*target_credit(data,e),standard or 1)
                self.fixed[e.id]+=sum(req.get((e.id,d)) in ('CT','DT') for d in active)*self.policy['minutes_per_credit']
            for row in entries(data):
                if row['id'] not in seen and date.fromisoformat(row['day']).year in years:
                    self.manual[row['employee_id']]+=row['minutes'];seen.add(row['id'])
        self.weights=normalized({i:w for i,w in self.weights.items() if w})

    def counts(self,codes):
        result={i:self.manual.get(i,0) for i in self.weights}
        for f in self.frames:
            for e in f.data.employees:
                if e.id not in result:continue
                for d in month_days(f.data.year,f.data.month):
                    if employee_on(f.data,e,d).group!='SHIFT':continue
                    code=self.fair_prefix.get((e.id,d),codes.get((e.id,d),f.baseline[e.id,d]))
                    result[e.id]+=cell_minutes(f.data,code,self.policy)
        return result

    def score(self,codes):
        values=self.counts(codes);W=sum(self.weights.values());C=sum(values.values())
        deviations=[abs(W*values[i]-w*C) for i,w in self.weights.items()]
        return max(deviations,default=0),sum(deviations)

    def expressions(self,linked,codes,indices=None):
        counts=self.counts(codes);p=self.policy;denom=p['minutes_per_credit']
        indices=list(range(len(self.frames))) if indices is None else indices
        for local,j in enumerate(indices):
            f=self.frames[j];req=request_map(f.data)
            for e in f.data.employees:
                if e.id not in counts:continue
                for d in month_days(f.data.year,f.data.month):
                    key=e.id,d
                    if key in self.fair_prefix or employee_on(f.data,e,d).group!='SHIFT':continue
                    expr=sum(linked.x[e.id,d,s]*(denom+p['shift_minutes'][str(s)]) for s in (1,2,3))
                    expr+=denom*int(req.get(key) in ('CT','DT'))
                    counts[e.id]+=expr-cell_minutes(f.data,codes.get(key,f.baseline[key]),p)
        return counts

    def terms(self,linked,codes,indices=None):
        values=self.expressions(linked,codes,indices);W=sum(self.weights.values());C=sum(values.values())
        cap=max(1,W*(sum(self.manual.values())+len(self.frames)*31*max(self.policy['minutes_per_credit']+max(self.policy['shift_minutes'].values()),1)*max(1,len(values))))
        if cap>=2**60:raise ValueError('Trọng số công quy đổi quá lớn cho CP-SAT.')
        dev=[]
        for i,w in self.weights.items():
            v=linked.model.new_int_var(0,cap,f'converted_deviation_{i}');linked.model.add_abs_equality(v,W*values[i]-w*C);dev.append(v)
        return [('CONVERTED_YEAR_MAX',linked.maximum(dev,cap,'converted_year_max')),('CONVERTED_YEAR_SUM',sum(dev))]

    def adjusted_weights(self,weights):
        return duty_weights(weights,self.weights,self.counts({}),self.manual,self.fixed)
