"""Same read-only snapshot, SQL count and median latency across checkouts."""
import argparse,json,statistics,sys,tempfile,time
from pathlib import Path


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--database',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--year',type=int,required=True)
    parser.add_argument('--month-id',type=int,required=True)
    parser.add_argument('--repeats',type=int,default=3)
    args=parser.parse_args();root=args.root.resolve();sys.path.insert(0,str(root))
    from autoshift5.db import backup
    from autoshift5.api import create_app
    from fastapi.testclient import TestClient
    from sqlalchemy import event
    with tempfile.TemporaryDirectory() as temp:
        database=Path(temp)/'copy.db';backup(args.database,database)
        if (root/'autoshift5/migration_service.py').exists():
            from autoshift5.migration_service import upgrade_database
            upgrade_database(database,backup_directory=Path(temp)/'backups')
        app=create_app(database,start_workers=False);engine=app.state.service.engine
        result={};counter=[0]
        def record(*_):counter[0]+=1
        with TestClient(app) as client:
            event.listen(engine,'before_cursor_execute',record)
            routes=[f'/api/months/{args.month_id}/calendar',f'/api/business/months/{args.month_id}?kind=V0',
                f'/api/business/years/{args.year}',f'/api/work-credit/{args.year}',f'/api/admin-support?day={args.year}-04-01','/api/jobs']
            for route in routes:
                samples=[]
                for _ in range(args.repeats):
                    counter[0]=0;start=time.perf_counter();response=client.get(route);seconds=time.perf_counter()-start
                    if response.status_code!=200:raise RuntimeError((route,response.status_code,response.text[:200]))
                    samples.append(dict(status=response.status_code,seconds=seconds,queries=counter[0],bytes=len(response.content)))
                result[route]=dict(samples=samples,median_seconds=statistics.median(x['seconds'] for x in samples),median_queries=statistics.median(x['queries'] for x in samples))
            event.remove(engine,'before_cursor_execute',record)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')
    print(json.dumps({key:{k:v for k,v in value.items() if k!='samples'} for key,value in result.items()}))


if __name__=='__main__':main()
