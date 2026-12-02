"""Real worker exit, durable recovery and a locked SQLite write retry."""
from dataclasses import replace
from datetime import date
from time import monotonic,sleep
from sqlalchemy import select,func
from fastapi.testclient import TestClient
from tests.test_v50 import DBCase,fixture,seed_month
from autoshift5 import models as m
from autoshift5.api import create_app
from autoshift5.jobs import JobManager
from autoshift5.schemas import JobInput


class JobRecoveryTests(DBCase):
    def test_abrupt_owned_worker_exit_is_failed_without_partial_schedule(self):
        data,codes=fixture();data=replace(data,rules={**data.rules,'optimization':{k:True for k in data.rules['optimization']}})
        with self.service.sessions.begin() as s:mid=seed_month(s,data,codes);old=s.get(m.PlanningMonth,mid).current_version_id
        job=self.service.enqueue(JobInput(revision=1,mode='FRESH',month_id=mid,budget=60))
        manager=JobManager(self.service,self.path);self.addCleanup(manager.shutdown)
        manager.launch(job['id'])
        with manager.lock:process=manager.processes[job['id']]
        # Kill exactly the process launched/owned by this test, never a listener.
        process.kill()
        end=monotonic()+15
        while self.service.job(job['id'])['status'] in ('QUEUED','RUNNING','CANCELLING') and monotonic()<end:sleep(.05)
        result=self.service.job(job['id'])
        self.assertEqual(result['status'],'FAILED',result)
        self.assertIn('exit=',result['error']);self.assertIsNotNone(result['finished_at'])
        with self.service.sessions() as s:
            self.assertEqual(s.get(m.PlanningMonth,mid).current_version_id,old)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.ScheduleVersion)),1)

    def test_restart_interrupts_unfinished_job_and_preserves_current_version(self):
        _,_,mid=self.seed()
        job=self.service.enqueue(JobInput(revision=1,mode='FRESH',month_id=mid,budget=5))
        with self.service.sessions.begin() as s:
            old=s.get(m.PlanningMonth,mid).current_version_id;s.get(m.SolverRun,job['id']).status='RUNNING'
        JobManager(self.service,self.path).recover()
        result=self.service.job(job['id'])
        self.assertEqual(result['status'],'INTERRUPTED');self.assertTrue(result['cancel_requested'])
        self.assertIsNotNone(result['finished_at'])
        with self.service.sessions() as s:self.assertEqual(s.get(m.PlanningMonth,mid).current_version_id,old)
        self.assertEqual(self.service.enqueue(JobInput(revision=1,mode='FRESH',month_id=mid,budget=1))['status'],'QUEUED')

    def test_locked_database_fails_cleanly_then_same_request_can_be_retried(self):
        _,_,mid=self.seed()
        body=dict(revision=1,employee_ids=[1],from_date='2028-01-01',to_date='2028-01-01',code='BKD',status='APPROVED')
        with TestClient(create_app(self.path,start_workers=False)) as client:
            with self.engine.begin() as owner:
                owner.exec_driver_sql('UPDATE input_state SET revision=revision WHERE id=1')
                response=client.post('/api/requests/batch',json=body)
                self.assertEqual(response.status_code,409,response.text)
                self.assertIn('CSDL đang được thay đổi',response.json()['detail'])
            retried=client.post('/api/requests/batch',json=body)
            self.assertEqual(retried.status_code,200,retried.text)
            self.assertEqual(len(retried.json()['requests']),1)
        with self.service.sessions() as s:
            self.assertEqual(s.scalar(select(func.count()).select_from(m.Request)),1)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.RequestRevision)),1)
