"""Reproducible comparison against an explicitly supplied checkout; synthetic fixtures, real solver."""
import argparse,json,sys,tempfile,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
sys.path.insert(0,str(args.root.resolve()))
from sqlalchemy.orm import sessionmaker
from tests.test_v50 import fixture,seed_month
from autoshift5 import models as m
from autoshift5.db import make_engine,initialize,revision
from autoshift5.services import Service
from autoshift5.schemas import JobInput,RequestBatch
from autoshift5.worker import execute
from autoshift5.annual import confirm_plan
from autoshift5.domain import LOCAL_TZ
from datetime import datetime,date

out={'fixture':'18 leaders, one permission each, 3-on/3-off; fixed annual requests; not production staffing','root':str(args.root)}
with tempfile.TemporaryDirectory() as temp:
    engine=make_engine(Path(temp)/'annual.db');initialize(engine);service=Service(engine)
    with service.sessions.begin() as s:
        plan=m.AnnualPlan(name='Benchmark 12 months',year=2028);s.add(plan);s.flush();pid=plan.id
        for n in range(1,13):
            data,codes=fixture(2028,n,fixed=True);seed_month(s,data,plan_id=pid)
    start=time.perf_counter();job=service.enqueue(JobInput(revision=1,mode='ANNUAL',annual_plan_id=pid,budget=45));execute(engine,job['id'])
    result=service.job(job['id']);out['annual']={'seconds':round(time.perf_counter()-start,3),'status':result['status'],'error':result['error'],'result':result['result']}
    if result['status']=='SUCCEEDED':
        confirm_plan(service,pid,result['result']['version_ids'],1);out['annual']['confirmed_months']=len(result['result']['version_ids'])
    engine.dispose()
    engine=make_engine(Path(temp)/'repair.db');initialize(engine);service=Service(engine)
    with service.sessions.begin() as s:
        data,codes=fixture();mid=seed_month(s,data,codes)
    service.request_batch(RequestBatch(revision=1,employee_ids=[7],from_date=date(2028,1,1),to_date=date(2028,1,1),code='OFF',status='APPROVED'))
    requests=service.requests();start=time.perf_counter()
    job=service.enqueue(JobInput(revision=2,mode='REPAIR',month_id=mid,request_ids=[r['id'] for r in requests],as_of=datetime(2027,12,1,tzinfo=LOCAL_TZ),budget=8))
    execute(engine,job['id']);result=service.job(job['id']);out['repair']={'seconds':round(time.perf_counter()-start,3),'status':result['status'],'error':result['error'],'result':result['result']}
    if hasattr(m,'BusinessSchedule'):
        from autoshift5 import business as b
        from autoshift5.business_api import Approval,Swap
        # Benchmark independent V2 validation/transaction on an untouched valid baseline.
        with service.sessions.begin() as s:
            row=b.lifecycle(s,mid);row.v1_id=s.get(m.PlanningMonth,mid).baseline_version_id
            # The historical version is a fixture; approval is still validated normally.
            for req in s.query(m.Request).all():req.status='CANCELLED'
            s.flush()
            from autoshift5.repository import snapshot
            from autoshift5.version_service import save_version
            from autoshift5.validation import validate_month
            snap=snapshot(s,mid)
            row.v1_id=save_version(s,mid,snap,codes,validate_month(data,codes).to_dict(),source='REPAIR').id
        b.approve(service,mid,Approval(revision=2,actor='Benchmark'))
        payload=Swap(revision=3,operational_revision=1,actor='Benchmark',consent=[7,10],edits=[dict(employee_id=7,day='2028-01-01',code='OFF'),dict(employee_id=10,day='2028-01-01',code='2')])
        start=time.perf_counter();b.swap(service,mid,payload);preview=time.perf_counter()-start
        start=time.perf_counter();b.swap(service,mid,payload,True);commit=time.perf_counter()-start
        out['swap']={'preview_seconds':round(preview,4),'validate_and_commit_seconds':round(commit,4)}
    engine.dispose()
args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
print(json.dumps({k:{a:b for a,b in v.items() if a!='result'} if isinstance(v,dict) else v for k,v in out.items()},ensure_ascii=False))
