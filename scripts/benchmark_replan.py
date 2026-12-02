"""Reproducible synthetic comparison; never accesses the production database."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from dataclasses import replace
from contextlib import ExitStack
from tests.test_v50 import fixture,seed_month
from autoshift5 import models as m
from autoshift5.db import make_engine,initialize,ROOT
from autoshift5.services import Service
from autoshift5.replan import ReplanInput,StaffChange,enqueue,frames_for,result_codes
from autoshift5.replan_worker import objective_for
from autoshift5.worker import execute
from autoshift5.cascade_model import previous_with
from core.engine.autoshift_engine import run_schedule
from core.engine.engine_config import EngineOptions


def main():
    with TemporaryDirectory() as tmp, ExitStack() as cleanup:
        engine=make_engine(Path(tmp)/'benchmark.db');initialize(engine);service=Service(engine)
        cleanup.callback(engine.dispose)
        with service.sessions.begin() as s:
            plan=m.AnnualPlan(year=2028,name='Synthetic benchmark',status='PLANNED',baseline_frozen=True);s.add(plan);s.flush();pid=plan.id
            for number in range(7,13):
                data,codes=fixture(2028,number);seed_month(s,data,codes,plan_id=pid)
        raw=ReplanInput(revision=1,effective_date='2028-07-01',reason='Synthetic withdrawal from 18 to 17 SHIFT',
            changes=[StaffChange(employee_id=7,group='INACTIVE')],budget=60)
        job=enqueue(service,pid,raw);start=perf_counter();execute(engine,job['id']);replan_seconds=perf_counter()-start
        result=service.job(job['id'])
        with service.sessions() as s:
            run=s.get(m.SolverRun,job['id']);ledger,frames,_,original=frames_for(s,run)
            objective=objective_for(s,run,ledger,frames,original)
            replan=result_codes(s,run)
        fresh={};start=perf_counter();fresh_status='FEASIBLE'
        for f in frames:
            data=previous_with(f.data,fresh)
            out=run_schedule(data,f.prefs,root=ROOT,options=EngineOptions(base_time=10,ideal_time=0,fresh=True,lns_seed=2027),
                checkpoint_file=Path(tmp)/f'fresh_{f.month_id}.json',work_policy=f.work_policy,emit=lambda *a:None)
            if out.codes is None:fresh_status=out.status;break
            fresh.update(out.codes)
        fresh_seconds=perf_counter()-start
        def report(codes,status,seconds):
            if len(codes)!=sum(len(f.baseline) for f in frames):return dict(status=status,seconds=round(seconds,3),complete=False)
            info=objective.report(codes)
            changes=[k for k,c in codes.items() if c!=original.get(k,'OFF')]
            required=[k for k in changes if k[0]==7]
            return dict(status=status,seconds=round(seconds,3),complete=True,changed_cells=len(changes),direct_withdrawal_cells=len(required),
                other_cells=len(changes)-len(required),affected_people=len({i for i,d in changes}),overtime=info['overtime'],admin=info['admin'],
                annual_score=info['score'],employees=info['employees'])
        raw=dict(fixture='Synthetic 18 one-type SHIFT leaders, 3-on/3-off; test-only maximum 3 nights. July–December 2028. Withdraw morning employee 7.',
            budget_each=60,replan=report(replan,result['status'],replan_seconds),fresh=report(fresh,fresh_status,fresh_seconds))
        path=Path('artifacts/replan-benchmark.json');path.write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({k:({j:v for j,v in item.items() if j!='employees'} if isinstance(item,dict) else item) for k,item in raw.items()},ensure_ascii=False))
        engine.dispose()


if __name__=='__main__':main()
