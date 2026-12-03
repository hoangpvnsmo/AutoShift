"""Deterministic single-worker CP and independent nine-layer vectors.

This measures hard-model/workforce optimization. It does not claim global
optimality of later quality tiers; benchmark_business exercises full workflows.
No names, assignments or other personal data are written to the result.
"""
import argparse,hashlib,json,random,sqlite3,statistics,sys,time
from contextlib import closing
from dataclasses import replace
from datetime import date
from pathlib import Path


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True)
    p.add_argument('--database',type=Path,required=True);p.add_argument('--month-id',type=int,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--repeats',type=int,default=3)
    p.add_argument('--seconds',type=float,default=3);p.add_argument('--models-only',action='store_true')
    args=p.parse_args();sys.path.insert(0,str(args.root.resolve()))
    from tests.test_v50 import fixture
    from tests.test_admin_support import admin_fixture
    from core.data.models import Request
    from core.model.engine_model import build_stage3
    from core.validation.admin_checks import check_admin_credits
    from core.engine.checkpoint import digest
    from validator.quality import validate_quality,score_vector
    from autoshift5.domain import deserialize,serialize
    from ortools.sat.python import cp_model
    demo,codes=fixture();cases=[('demo',demo,codes,False)]
    dense=replace(demo,requests=tuple(Request(i,d,c) for n,((i,d),c) in enumerate(sorted(codes.items())) if n%4!=0))
    cases.append(('dense-requests',dense,codes,False))
    short=replace(demo,employees=demo.employees[:12],previous={k:c for k,c in demo.previous.items() if k[0]<=12})
    cases.append(('insufficient-staff',short,{k:c for k,c in codes.items() if k[0]<=12},False))
    admin,ac=admin_fixture(support=True);exceptions=[]
    for i in range(19,24):
        for first,last,allowed in ((1,5,False),(6,12,True),(13,20,False),(21,30,True)):
            exceptions.append(dict(employee_id=i,**{'from':f'2028-04-{first:02d}','until':f'2028-04-{last:02d}'},allowed=allowed))
    admin=replace(admin,rules={**admin.rules,'admin_support_permissions':dict(defaults={str(i):False for i in range(19,24)},exceptions=exceptions)})
    cases.append(('many-admin-exceptions',admin,ac,False))
    for seed in (7,29,83):
        ids=[e.id for e in demo.employees];permuted=list(ids);random.Random(seed).shuffle(permuted);mapping=dict(zip(ids,permuted))
        data=replace(demo,employees=tuple(replace(e,id=mapping[e.id]) for e in demo.employees),previous={(mapping[i],d):c for (i,d),c in demo.previous.items()})
        cases.append(('random-id-permutation-'+str(seed),data,{(mapping[i],d):c for (i,d),c in codes.items()},False))
    with closing(sqlite3.connect(args.database)) as db:
        vid=db.execute('SELECT baseline_version_id FROM planning_months WHERE id=?',(args.month_id,)).fetchone()[0]
        raw=db.execute('SELECT i.payload FROM input_snapshots i JOIN schedule_versions v ON v.snapshot_id=i.id WHERE v.id=?',(vid,)).fetchone()[0]
        real,prefs=deserialize(json.loads(raw));baseline={(i,date.fromisoformat(d)):c for i,d,c in db.execute('SELECT employee_id,day,code FROM schedule_assignments WHERE version_id=?',(vid,))}
    cases.extend([('representative-snapshot',real,baseline,False),('representative-fixed-vector',real,baseline,True)])
    results=[]
    for name,data,baseline,fixed in cases:
        runs=[]
        for repeat in range(1 if args.models_only else args.repeats):
            start=time.perf_counter();ctx,_,_,_=build_stage3(data)
            if fixed:
                for key,var in ctx.x.items():ctx.model.add(var==int(baseline[key[0],key[1]]==str(key[2])))
            model_digest=hashlib.sha256(str(ctx.model.proto).encode('utf-8')).hexdigest()
            if args.models_only:
                runs.append(dict(status='MODEL_ONLY',model_digest=model_digest,seconds=round(time.perf_counter()-start,6)));continue
            solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=2027
            solver.parameters.max_time_in_seconds=args.seconds
            status=solver.solve(ctx.model);row=dict(status=solver.status_name(status),seconds=round(time.perf_counter()-start,6),model_digest=model_digest)
            if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
                assignments={(i,d):next((s for s in ctx.shifts if solver.value(ctx.x[i,d,s])),0) for i,d in ctx.worked}
                errors,cells,_=check_admin_credits(data,ctx.days,assignments)
                report=validate_quality(data,cells);changes=[k for k,c in cells.items() if c!=baseline.get(k)]
                row.update(hard_errors=len(report.errors)+len(errors),pending=list(report.hard_pending),
                    objective_vector=score_vector(report),changed_cells=len(changes),affected_people=len({i for i,d in changes}),
                    workforce_objective=solver.objective_value,workforce_bound=solver.best_objective_bound)
                if row['hard_errors']:raise RuntimeError((name,row))
            runs.append(row)
        result=dict(case=name,input_digest=digest(serialize(data)),fixed=fixed,runs=runs,median_seconds=statistics.median(r['seconds'] for r in runs))
        results.append(result);print(json.dumps({k:v for k,v in result.items() if k not in ('runs','input_digest')}),flush=True)
    out=dict(seed=2027,workers=1,time_limit=args.seconds,repeats=args.repeats,models_only=args.models_only,scope='Hard model and workforce objective; independent complete quality vectors',cases=results)
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')


if __name__=='__main__':main()
