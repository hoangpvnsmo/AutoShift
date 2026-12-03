"""REPLAN scores and CP expressions over one immutable annual ledger.

Windows share the same reference and weights. Only modeled months contribute
variables; other months remain constants. The solver stays in CASCADE.
"""
from collections import defaultdict
from fractions import Fraction
from datetime import date
from core.data.calendar_utils import month_days,standard_credit
from core.data.effective_staff import employee_on
from core.validation.credit_checks import target_credit,request_map,demand_requirements
from core.data.overtime import ConvertedBalance,cell_minutes
from core.engine.engine_config import STAGES
from validator.quality import validate_quality,score_vector
from .year_metrics import normalized,weighted_deviation,SHIFT
from .repair import indicator_difference
from .cascade_model import previous_with
from .domain import CODE_ID
from . import models as m
from .schedule_sources import require

METRICS=('total_shifts','work','shift_1','shift_2','shift_3','weekend','holiday')
MONTH_METRICS=('work','total_shifts')


class ReplanObjective:
    anytime=True
    def __init__(self,ledger,frames,original,effective,direct_ids,fair_prefix=None):
        self.ledger,self.frames,self.original,self.effective=ledger,frames,original,effective
        self.direct_ids=set(direct_ids);self.fair_prefix=fair_prefix or {}
        self.all_frames=[*ledger,*frames]
        self.people={e.id:e for f in self.all_frames for e in f.data.employees}
        self.reference={k:c for f in frames for k,c in f.baseline.items()}
        self.level=2;self.zero_resources=False;self.preserve=False;self.start_at=0
        self.requests={f.month_id:request_map(f.data) for f in self.all_frames}
        self.states={f.month_id:{(e.id,d):employee_on(f.data,e,d) for e in f.data.employees
            for d in month_days(f.data.year,f.data.month)} for f in self.all_frames}
        self.weights={name:defaultdict(int) for name in METRICS};self.month_groups=[]
        for f in self.all_frames:
            data=f.data;req=self.requests[f.month_id];states=self.states[f.month_id]
            standard=standard_credit(data);groups=defaultdict(dict)
            for e in data.employees:
                ratio=Fraction(target_credit(data,e),standard or 1)
                active=[d for d in month_days(data.year,data.month) if states[e.id,d].group=='SHIFT']
                for d in active:
                    for name in METRICS:
                        if name!='work' and req.get((e.id,d)) in ('CT','DT','BKD','OFF'):continue
                        if name.startswith('shift_') and int(name[-1]) not in states[e.id,d].allowed_shifts:continue
                        if name=='weekend' and d.weekday()<5:continue
                        if name=='holiday' and d not in data.holidays:continue
                        self.weights[name][e.id]+=round(1000*ratio)
                if f not in frames or not active:continue
                rights=tuple(sorted({states[e.id,d].allowed_shifts for d in active}))
                for name in MONTH_METRICS:
                    unavailable=('OFF','BKD') if name=='work' else ('OFF','BKD','CT','DT')
                    days=sum(req.get((e.id,d)) not in unavailable and
                        bool(states[e.id,d].allowed_shifts or req.get((e.id,d)) in ('CT','DT')) for d in active)
                    if days:groups[name,rights][e.id]=Fraction(days)*ratio
            for (name,rights),values in groups.items():
                weights=normalized({i:round(1000*v) for i,v in values.items() if v>0})
                if len(weights)>1:self.month_groups.append((f,name,weights))
        self.weights={name:normalized(dict(values)) for name,values in self.weights.items()}
        self.converted=ConvertedBalance(self.all_frames,fair_prefix=self.fair_prefix)
        if self.converted.enabled:
            self.weights={name:self.converted.adjusted_weights(values) for name,values in self.weights.items()}
        self._quality_constants={}

    @property
    def quality_enabled(self):
        return self.level==2 and any(self.active(f,tier) for f in self.frames for tier in range(1,9))

    @property
    def solver_workers(self):return 8 if self.level==0 else 1

    def active(self,frame,tier):
        flag=STAGES[tier].flag
        return flag is None or frame.data.rules.get('optimization',{}).get(flag,True)

    def code(self,f,key,flat):
        return self.fair_prefix.get(key,flat.get(key,self.reference.get(key,f.baseline[key])))

    def counts(self,flat):
        counts={name:defaultdict(int) for name in METRICS};over=admin=0
        for f in self.all_frames:
            data=f.data;states=self.states[f.month_id];days=month_days(data.year,data.month)
            for e in data.employees:
                work=0;had_shift=False
                for d in days:
                    c=self.code(f,(e.id,d),flat);state=states[e.id,d];work+=data.rules['work_credit'][c]
                    admin+=int(state.group=='ADMIN' and c in SHIFT)
                    if state.group!='SHIFT':continue
                    had_shift=True;counts['work'][e.id]+=data.rules['work_credit'][c]
                    counts['total_shifts'][e.id]+=int(c in SHIFT)
                    for k in (1,2,3):counts['shift_'+str(k)][e.id]+=int(c==str(k))
                    counts['weekend'][e.id]+=int(c in SHIFT and d.weekday()>=5)
                    counts['holiday'][e.id]+=int(c in SHIFT and d in data.holidays)
                if had_shift:over+=max(0,work-target_credit(data,e))
        return counts,over,admin

    def monthly_counts(self,f,name,weights,flat):
        return {i:sum((f.data.rules['work_credit'][self.code(f,(i,d),flat)] if name=='work'
            else int(self.code(f,(i,d),flat) in SHIFT)) for d in month_days(f.data.year,f.data.month)
            if self.states[f.month_id][i,d].group=='SHIFT') for i in weights}

    def monthly_score(self,flat):
        result=[]
        for name in MONTH_METRICS:
            dev=[]
            for f,metric,weights in self.month_groups:
                if metric!=name:continue
                values=self.monthly_counts(f,name,weights,flat);W=sum(weights.values());total=sum(values.values())
                dev.extend((100*abs(W*values[i]-w*total)+W-1)//W for i,w in weights.items())
            result.extend((max(dev,default=0),sum(dev)))
        return result

    def exchange_score(self,context):
        """The same annual/month prefix, using YEAR BALANCE's incremental counts."""
        initial,totals,_,_=context.counts(context.original)
        counts,_,admin=self.counts(self.reference);converted=self.converted.counts(self.reference)
        offsets={name:{i:counts[name][i]-initial[i][name] for i in initial} for name in ('total_shifts','work')}
        converted_offset={i:converted.get(i,0)-initial[i].get('converted_minutes',0) for i in initial}
        index={f.month_id:j for j,f in enumerate(context.frames)};month_offsets={}
        for f,name,weights in self.month_groups:
            actual=self.monthly_counts(f,name,weights,self.reference);j=index[f.month_id]
            month_offsets.setdefault((f.month_id,name),{}).update({i:actual[i]-totals[i,j] for i in weights})
        fair_delta={};over_people=[]
        for j,f in enumerate(context.frames):
            for e in f.data.employees:
                fair_delta[e.id,j]=sum(f.data.rules['work_credit'][c]-f.data.rules['work_credit'][context.original[k]] for k,c in self.fair_prefix.items() if k[0]==e.id and k in f.baseline)
                if any(self.states[f.month_id][e.id,d].group=='SHIFT' for d in month_days(f.data.year,f.data.month)):over_people.append((e.id,j,target_credit(f.data,e)))
        def score(rows,monthly,resource,changed):
            over=sum(max(0,monthly[i,j]+fair_delta[i,j]-target) for i,j,target in over_people)
            out=[over,admin]
            if self.converted.enabled:
                values={i:rows[i]['converted_minutes']+converted_offset[i] for i in self.converted.weights}
                out.extend(weighted_deviation(values,self.converted.weights))
            for name in ('total_shifts','work'):
                values={i:rows[i][name]+offsets[name][i] for i in rows}
                out.extend(weighted_deviation(values,self.weights[name]))
            for name in MONTH_METRICS:
                dev=[]
                for f,metric,weights in self.month_groups:
                    if metric!=name:continue
                    j=index[f.month_id];values={i:monthly[i,j]+month_offsets[f.month_id,name][i] for i in weights}
                    W=sum(weights.values());total=sum(values.values())
                    dev.extend((100*abs(W*values[i]-w*total)+W-1)//W for i,w in weights.items())
                out.extend((max(dev,default=0),sum(dev)))
            return tuple(out)
        return score

    def score(self,flat):
        codes={**self.reference,**flat};counts,over,admin=self.counts(codes);out=[over,admin]
        if self.level==0:return out
        if self.converted.enabled:out.extend(self.converted.score(codes))
        for name in METRICS:
            out.extend(weighted_deviation(counts[name],self.weights[name]))
            if name=='work':out.extend(self.monthly_score(codes))
        if self.level==2:
            quality=[self._quality_constants.get(f.month_id) or score_vector(validate_quality(
                previous_with(f.data,codes),{k:codes[k] for k in f.baseline},prefs=f.prefs,work_policy=f.work_policy)) for f in self.frames]
            for tier in range(1,9):
                for column in range(len(quality[0][tier])):
                    out.append(sum(q[tier][column] for f,q in zip(self.frames,quality) if self.active(f,tier)))
        changes=[k for k,c in codes.items() if k[1]>=self.effective and c!=self.original.get(k,'OFF')]
        return out+[len(changes),len({i for i,d in changes if i not in self.direct_ids}),sum(13-d.month for i,d in changes)]

    def accepts_seed(self,codes):
        return not self.zero_resources or self.score(codes)[:2]==self.resource_floor

    @property
    def resource_floor(self):
        over=admin=0
        for f in self.ledger:
            data=f.data;days=month_days(data.year,data.month);states=self.states[f.month_id]
            for e in data.employees:
                if any(states[e.id,d].group=='SHIFT' for d in days):
                    over+=max(0,sum(data.rules['work_credit'][f.baseline[e.id,d]] for d in days)-target_credit(data,e))
                admin+=sum(states[e.id,d].group=='ADMIN' and f.baseline[e.id,d] in SHIFT for d in days)
        return [over,admin]

    def _deviation(self,linked,values,weights,name,total=None):
        W=sum(weights.values());total=sum(values[i] for i in weights) if total is None else total
        scale=(self.converted.policy['minutes_per_credit']+max(self.converted.policy['shift_minutes'].values())) if name=='converted' else 1
        cap=max(1,W*(len(self.all_frames)*31*scale*max(1,len(self.people))+sum(self.converted.manual.values())));dev=[]
        if cap>=2**60:raise ValueError('Trọng số cân bằng quá lớn.')
        for i,w in weights.items():
            v=linked.model.new_int_var(0,cap,f'{name}_dev_{i}')
            linked.model.add_abs_equality(v,W*values[i]-w*total);dev.append(v)
        return linked.maximum(dev,cap,name+'_max'),sum(dev)

    def _total(self,linked,name,weights,total,minutes=False,only_month=None):
        """Exact staffing makes totals sparse: demand minus other assignments."""
        p=self.converted.policy;den=p['minutes_per_credit'] if minutes else 1
        for f in linked.frames:
            if only_month is not None and f.month_id!=only_month:continue
            states=self.states[f.month_id];req=self.requests[f.month_id];demand=demand_requirements(f.data)
            for d in month_days(f.data.year,f.data.month):
                if name=='weekend' and d.weekday()<5 or name=='holiday' and d not in f.data.holidays:continue
                variable={e.id for e in f.data.employees if e.id in weights and states[e.id,d].group=='SHIFT' and (e.id,d) not in self.fair_prefix}
                if not variable:continue
                def contribution(c):
                    if minutes:return cell_minutes(f.data,c,p)
                    if name=='work':return f.data.rules['work_credit'][c]
                    return int(c==name[-1]) if name.startswith('shift_') else int(c in SHIFT)
                total-=sum(contribution(self.code(f,(i,d),{})) for i in variable)
                if name=='work':total+=den*sum(req.get((i,d)) in ('CT','DT') for i in variable)
                shifts=(int(name[-1]),) if name.startswith('shift_') else (1,2,3)
                for k in shifts:
                    other=sum(linked.x[e.id,d,k] for e in f.data.employees if e.id not in variable and k in states[e.id,d].allowed_shifts)
                    total+=(demand[d,k]-other)*(den+p['shift_minutes'][str(k)] if minutes else 1)
        return total

    def _converted_terms(self,linked):
        indices=[next(j for j,f in enumerate(self.all_frames) if f.month_id==w.month_id) for w in linked.frames]
        values=self.converted.expressions(linked,self.reference,indices)
        total=self._total(linked,'work',self.converted.weights,sum(self.converted.counts(self.reference).values()),True)
        terms=self._deviation(linked,values,self.converted.weights,'converted',total)
        return list(zip(('CONVERTED_YEAR_MAX','CONVERTED_YEAR_SUM'),terms))

    def terms(self,linked):
        self._quality_constants={}
        counts,over,admin=self.counts({});monthly={};modeled={f.month_id for f in linked.frames}
        reference_totals={name:sum(counts[name][i] for i in self.weights[name]) for name in METRICS}
        month_fixed={name:[] for name in MONTH_METRICS}
        for local,f in enumerate(linked.frames):
            data=f.data;days=month_days(data.year,data.month);cr=linked.credits[local];states=self.states[f.month_id];req=self.requests[f.month_id]
            for e in data.employees:
                active=[d for d in days if states[e.id,d].group=='SHIFT']
                if active:
                    old=sum(data.rules['work_credit'][self.code(f,(e.id,d),{})] for d in days)
                    delta=sum(data.rules['work_credit'][c]-data.rules['work_credit'][f.baseline[k]] for k,c in self.fair_prefix.items() if k[0]==e.id and k in f.baseline)
                    over+=linked.maximum([cr.total[e.id]+delta-target_credit(data,e),0],len(days),f'excess_{f.month_id}_{e.id}')-max(0,old-target_credit(data,e))
                admin+=sum(linked.worked[e.id,d]-int(self.code(f,(e.id,d),{}) in SHIFT) for d in days if states[e.id,d].group=='ADMIN')
                if self.preserve:
                    for d in active:
                        c=self.original.get((e.id,d),'OFF')
                        if c in SHIFT and int(c) in states[e.id,d].allowed_shifts and req.get((e.id,d),c)==c:linked.model.add(linked.values[e.id,d]==CODE_ID[c])
                if self.level==0:continue
                for d in active:
                    key=e.id,d
                    if key in self.fair_prefix:continue
                    c=self.code(f,key,{});w=linked.worked[key]
                    counts['work'][e.id]+=w+int(req.get(key) in ('CT','DT'))-data.rules['work_credit'][c]
                    counts['total_shifts'][e.id]+=w-int(c in SHIFT)
                    for k in (1,2,3):counts['shift_'+str(k)][e.id]+=linked.x[e.id,d,k]-int(c==str(k))
                    if d.weekday()>=5:counts['weekend'][e.id]+=w-int(c in SHIFT)
                    if d in data.holidays:counts['holiday'][e.id]+=w-int(c in SHIFT)
        out=[('OVERTIME',over),('ADMIN',admin)]
        if self.zero_resources:
            for (_,term),floor in zip(out,self.resource_floor):linked.model.add(term==floor)
        if self.level==0:
            self.lower_bounds=self.resource_floor
            return out
        if self.converted.enabled:out.extend(self._converted_terms(linked))
        for f,name,weights in self.month_groups:
            values=self.monthly_counts(f,name,weights,{})
            W=sum(weights.values())
            if f.month_id not in modeled:
                total=sum(values.values())
                dev=[(100*abs(W*values[i]-w*total)+W-1)//W for i,w in weights.items()]
                monthly.setdefault(name,[]).extend(dev);month_fixed[name].extend(dev)
                continue
            total=self._total(linked,name,weights,sum(values.values()),only_month=f.month_id)
            if f.month_id in modeled:
                for i in weights:
                    for d in month_days(f.data.year,f.data.month):
                        key=i,d
                        if self.states[f.month_id][key].group!='SHIFT' or key in self.fair_prefix:continue
                        c=self.code(f,key,{})
                        values[i]+=linked.worked[key]+(int(self.requests[f.month_id].get(key) in ('CT','DT')) if name=='work' else 0)-(f.data.rules['work_credit'][c] if name=='work' else int(c in SHIFT))
            dev=[]
            for i,w in weights.items():
                v=linked.model.new_int_var(0,100*W*31,f'month_abs_{f.month_id}_{name}_{i}')
                linked.model.add_abs_equality(v,100*(W*values[i]-w*total))
                unit=linked.model.new_int_var(0,3100,f'month_dev_{f.month_id}_{name}_{i}')
                linked.model.add(W*unit>=v);linked.model.add(W*unit<=v+W-1);dev.append(unit)
            monthly.setdefault(name,[]).extend(dev)
        for name in METRICS:
            total=self._total(linked,name,self.weights[name],reference_totals[name])
            out.extend(zip((name+'_MAX',name+'_SUM'),self._deviation(linked,counts[name],self.weights[name],name,total)))
            if name=='work':
                for metric in MONTH_METRICS:
                    dev=monthly.get(metric,[])
                    out.extend([('MONTH_'+metric+'_MAX',linked.maximum(dev,3100,'month_'+metric)),('MONTH_'+metric+'_SUM',sum(dev))])
        if self.level==2:
            from core.engine.checkpoint import LENGTHS
            for f in self.frames:
                if f.month_id not in modeled:self._quality_constants[f.month_id]=score_vector(validate_quality(previous_with(f.data,self.reference),{k:self.reference[k] for k in f.baseline},prefs=f.prefs,work_policy=f.work_policy))
            for tier in range(1,9):
                for column in range(LENGTHS[tier]):
                    const=sum(q[tier][column] for mid,q in self._quality_constants.items() if self.active(next(f for f in self.frames if f.month_id==mid),tier))
                    out.append((f'QUALITY_{tier}_{column}',const+sum(q[tier][column] for f,q in zip(linked.frames,linked.qualities) if self.active(f,tier))))
        outside=[k for k,c in self.reference.items() if k not in linked.values and k[1]>=self.effective and c!=self.original.get(k,'OFF')]
        changed={k:indicator_difference(linked.model,v,CODE_ID[self.original.get(k,'OFF')],f'changed_{k}') for k,v in linked.values.items() if k[1]>=self.effective}
        affected={i:[] for i,d in outside if i not in self.direct_ids}
        for (i,d),v in changed.items():
            if i not in self.direct_ids:affected.setdefault(i,[]).append(v)
        outside_people={i for i,d in outside}
        out += [('CHANGES',len(outside)+sum(changed.values())),('OTHER_PEOPLE',sum(1 if i in outside_people else linked.maximum(v,1,f'affected_{i}') for i,v in affected.items())),('NEAR_MONTHS',sum(13-d.month for i,d in outside)+sum((13-d.month)*v for (i,d),v in changed.items()))]
        self.lower_bounds=self.resource_floor+[0]*(len(out)-2)
        for j,(label,_) in enumerate(out):
            for name,values in month_fixed.items():
                if label=='MONTH_'+name+'_MAX':self.lower_bounds[j]=max(values,default=0)
                if label=='MONTH_'+name+'_SUM':self.lower_bounds[j]=sum(values)
        return out

    def report(self,flat):
        codes={**self.reference,**flat};counts,over,admin=self.counts(codes);converted=self.converted.counts(codes)
        actual={i:dict.fromkeys(METRICS,0) for i in self.people};participation=defaultdict(int);months=[]
        for f in self.all_frames:
            for e in f.data.employees:
                for d in month_days(f.data.year,f.data.month):
                    c=self.code(f,(e.id,d),codes);a=actual[e.id];a['work']+=f.data.rules['work_credit'][c];a['total_shifts']+=int(c in SHIFT)
                    for k in (1,2,3):a['shift_'+str(k)]+=int(c==str(k))
                    a['weekend']+=int(c in SHIFT and d.weekday()>=5);a['holiday']+=int(c in SHIFT and d in f.data.holidays)
                    participation[e.id]+=int(self.states[f.month_id][e.id,d].group=='SHIFT')
        for f in self.frames:
            ids={e.id for e in f.data.employees if any(self.states[f.month_id][e.id,d].group=='SHIFT' for d in month_days(f.data.year,f.data.month))}
            work=self.monthly_counts(f,'work',dict.fromkeys(ids),codes);shifts=self.monthly_counts(f,'total_shifts',dict.fromkeys(ids),codes)
            days=month_days(f.data.year,f.data.month)
            month_admin=sum(self.code(f,(e.id,d),codes) in SHIFT and self.states[f.month_id][e.id,d].group=='ADMIN' for e in f.data.employees for d in days)
            overtime=sum(max(0,sum(f.data.rules['work_credit'][self.code(f,(e.id,d),codes)] for d in days)-target_credit(f.data,e)) for e in f.data.employees if e.id in ids)
            months.append(dict(month=f.data.month,work_min=min(work.values(),default=0),work_max=max(work.values(),default=0),shifts_min=min(shifts.values(),default=0),shifts_max=max(shifts.values(),default=0),admin=month_admin,overtime=overtime))
        return dict(employees=[dict(employee_id=i,name=e.name,**actual[i],shift_days=participation[i],converted_credit=converted.get(i,0)/self.converted.policy['minutes_per_credit'],fairness_counts={name:values[i] for name,values in counts.items()},exposure={**{name:self.weights[name].get(i,0) for name in METRICS},'converted_credit':self.converted.weights.get(i,0)}) for i,e in self.people.items()],overtime=over,admin=admin,score=self.score(codes),months=months,converted_minutes=converted if self.converted.enabled else {},minutes_per_credit=self.converted.policy['minutes_per_credit'])


def objective_for(s,job,ledger,frames,original):
    fair={}
    for sid in job.snapshots:
        snap=require(s,m.InputSnapshot,sid)
        fair.update({(i,date.fromisoformat(d)):c for i,d,c in snap.payload['_context'].get('fair_prefix',[])})
    return ReplanObjective(ledger,frames,original,date.fromisoformat(job.options['effective_date']),[c['employee_id'] for c in job.options['changes']],fair)
