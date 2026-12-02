"""One sequential backend/frontend/SQLite/browser QA entry point.

Never starts a browser against the live DB or kills an existing listener.
Use --skip-backend only when its full log has already been captured separately.
"""
import argparse,json,os,shutil,socket,subprocess,sys,time,urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--node',default=shutil.which('node'))
    parser.add_argument('--skip-backend',action='store_true')
    parser.add_argument('--skip-e2e',action='store_true')
    parser.add_argument('--cases',default='business,replan,overtime,admin_support,management',help='Comma-separated isolated browser cases')
    parser.add_argument('--output',type=Path,default=ROOT/'artifacts/refactor/qa')
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    results=[]
    def run(name,command,*,cwd=ROOT,env=None,timeout=1800):
        print('RUN '+name,flush=True);start=time.perf_counter();log=args.output/(name+'.txt')
        try:
            with log.open('w',encoding='utf-8') as stream:
                result=subprocess.run(command,cwd=cwd,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=timeout)
            item=dict(name=name,status='PASS' if result.returncode==0 else 'FAIL',returncode=result.returncode)
        except (OSError,subprocess.TimeoutExpired) as exc:item=dict(name=name,status='BLOCKED',reason=str(exc))
        item.update(command=command,log=str(log),seconds=round(time.perf_counter()-start,3));results.append(item)
        print(json.dumps(item),flush=True)
        return item['status']=='PASS'
    if not args.skip_backend:run('backend',[sys.executable,'-X','utf8','scripts/run_tests.py'])
    if not args.node:
        results.append(dict(name='frontend',status='BLOCKED',reason='Specify --node with a Node executable'))
        built=False
    else:
        typed=run('typecheck',[args.node,'node_modules/vue-tsc/bin/vue-tsc.js','--noEmit'],cwd=ROOT/'frontend')
        tested=run('frontend',[args.node,'node_modules/vitest/vitest.mjs','run'],cwd=ROOT/'frontend')
        built=run('build',[args.node,'node_modules/vite/bin/vite.js','build'],cwd=ROOT/'frontend')
    run('architecture',[sys.executable,'-X','utf8','scripts/audit_project.py','--output',str(args.output/'architecture.json')])
    run('fresh-schema',[sys.executable,'-X','utf8','-m','autoshift5','--db',str(args.output/'fresh.db'),'init'])
    run('database-integrity',[sys.executable,'-X','utf8','scripts/check_database.py','--db',str(args.output/'fresh.db'),'--output',str(args.output/'integrity.json')])
    if not args.skip_e2e and built:
        # Build must finish BEFORE app creation: StaticFiles mounting depends on
        # assets existing, so concurrent Vite build/startup can produce a blank UI.
        cases=[('business','scripts.seed_business_e2e','artifacts/business_upgrade/e2e-db-path.txt'),
            ('replan','scripts.seed_replan_e2e','artifacts/replan-e2e-db.txt'),
            ('overtime','scripts.seed_business_e2e','artifacts/business_upgrade/e2e-db-path.txt'),
            ('admin_support','scripts.seed_admin_support_e2e','artifacts/business_upgrade/admin-support-e2e-db.txt'),
            ('management','scripts.seed_business_e2e','artifacts/business_upgrade/e2e-db-path.txt')]
        for name,module,pointer in cases:
            if name not in args.cases.split(','):continue
            if not run('seed-'+name,[sys.executable,'-X','utf8','-m',module]):continue
            database=Path((ROOT/pointer).read_text(encoding='utf-8').strip()).resolve()
            if not database.is_relative_to(ROOT/'artifacts'):raise RuntimeError('Fixture escaped the artifact directory')
            with socket.socket() as probe:
                if probe.connect_ex(('127.0.0.1',8880))==0:
                    results.append(dict(name='e2e-'+name,status='BLOCKED',reason='Port 8880 is occupied; no unrelated process was stopped'));break
            env={**os.environ,'AUTOSHIFT_DB':str(database),'AUTOSHIFT_E2E_URL':'http://127.0.0.1:8880'}
            server_log=(args.output/('server-'+name+'.txt')).open('w',encoding='utf-8')
            command=[sys.executable,'-X','utf8','-m','uvicorn','autoshift5.api:create_app','--factory','--host','127.0.0.1','--port','8880']
            server=subprocess.Popen(command,cwd=ROOT,env=env,stdout=server_log,stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
            try:
                started=time.monotonic()
                while True:
                    try:
                        with urllib.request.urlopen(env['AUTOSHIFT_E2E_URL']+'/api/health',timeout=1) as response:health=json.load(response)
                        if Path(health['database']).resolve()!=database:raise RuntimeError('Server database does not match its fixture')
                        break
                    except (OSError,ValueError):
                        if server.poll() is not None or time.monotonic()-started>30:raise RuntimeError('Fixture server did not start')
                        time.sleep(.2)
                run('e2e-'+name,[args.node,'scripts/e2e_'+name+'.cjs'],env=env,timeout=600)
            except RuntimeError as exc:results.append(dict(name='e2e-'+name,status='BLOCKED',reason=str(exc)))
            finally:
                if os.name=='nt':
                    # This is exactly the process tree created above, never an
                    # existing listener or a guessed PID from another session.
                    subprocess.run(['taskkill','/PID',str(server.pid),'/T','/F'],stdout=server_log,stderr=subprocess.STDOUT)
                else:server.terminate()
                try:server.wait(timeout=10)
                except subprocess.TimeoutExpired:server.kill();server.wait()
                server_log.close()
            run('integrity-'+name,[sys.executable,'-X','utf8','scripts/check_database.py','--db',str(database),
                '--output',str(args.output/('integrity-'+name+'.json'))])
    (args.output/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')
    print(json.dumps({status:sum(x['status']==status for x in results) for status in ('PASS','FAIL','BLOCKED')}),flush=True)
    return any(x['status']!='PASS' for x in results)


if __name__=='__main__':raise SystemExit(main())
