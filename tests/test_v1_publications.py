from datetime import date
from sqlalchemy import select,func
from tests.test_v50 import DBCase,ASOF
from autoshift5 import models as m,business as b
from autoshift5.publications import publish,latest
from autoshift5.repository import snapshot, codes_for
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.business_api import Approval
from autoshift5.schemas import Revision,RequestBatch,JobInput
from autoshift5.domain import Conflict
from autoshift5.worker import execute
from autoshift5.db import revision


class PublicationTests(DBCase):
    def prepare(self):
        data,codes,mid=self.seed()
        with self.service.sessions.begin() as s:
            snap=snapshot(s,mid)
            vid=save_version(s,mid,snap,codes,validate_month(data,codes).to_dict(),source='REPAIR').id
        return codes,mid,vid

    def test_publish_then_repair_and_republish_before_finalizing(self):
        codes,mid,first=self.prepare()
        first_publication=publish(self.service,mid,Revision(revision=1))
        repeated=publish(self.service,mid,Revision(revision=1))
        self.assertEqual(first_publication['publication']['id'],repeated['publication']['id'])
        with self.service.sessions() as s:
            row=s.get(m.BusinessSchedule,mid)
            self.assertIsNone(row.approved_at)
            self.assertEqual(s.get(m.ScheduleVersion,first).status,'DRAFT')
            self.assertEqual(revision(s),1)
            self.assertFalse(b.operational_codes(s,mid))
            self.assertFalse(list(b.ledger_versions(s,2028,2)))
        req=self.service.request_batch(RequestBatch(revision=1,employee_ids=[7],from_date=date(2028,1,1),to_date=date(2028,1,1),code='OFF'))
        with self.assertRaises(Conflict):publish(self.service,mid,Revision(revision=2))
        job=self.service.enqueue(JobInput(revision=2,mode='REPAIR',month_id=mid,request_ids=[r['id'] for r in req['requests']],as_of=ASOF,budget=8,repair_balance=False))
        self.assertEqual(job['options']['baseline_version_id'],first)
        execute(self.engine,job['id']);result=self.service.job(job['id'])
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        second=result['result']['version_ids'][0]
        with self.service.sessions() as s:
            self.assertEqual(latest(s,mid).version_id,first)
            self.assertEqual(s.get(m.BusinessSchedule,mid).v1_id,second)
            self.assertEqual(codes_for(s,first),codes)
            self.assertFalse(b.operational_codes(s,mid))
        publish(self.service,mid,Revision(revision=2))
        with self.service.sessions() as s:
            self.assertEqual(latest(s,mid).version_id,second)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.V1Publication)),2)
        b.approve(self.service,mid,Approval(revision=2,actor='Final approver'))
        with self.service.sessions() as s:
            self.assertEqual(b.operational_codes(s,mid),codes_for(s,second))
            self.assertIsNotNone(s.get(m.BusinessSchedule,mid).approved_at)
        with self.assertRaises(Conflict):publish(self.service,mid,Revision(revision=3))
        with self.assertRaises(Conflict):self.service.enqueue(JobInput(revision=3,mode='REPAIR',month_id=mid,as_of=ASOF))

    def test_publication_api_shows_frozen_published_reference_without_creating_v2(self):
        codes,mid,vid=self.prepare()
        from fastapi.testclient import TestClient
        from autoshift5.api import create_app
        with TestClient(create_app(self.path,start_workers=False)) as client:
            response=client.post(f'/api/business/months/{mid}/publish-preliminary',json={'revision':1})
            self.assertEqual(response.status_code,200,response.text)
            published=client.get(f'/api/business/months/{mid}?kind=V1&published=true').json()
            self.assertEqual(published['lifecycle']['v1_status'],'PRELIMINARY')
            self.assertTrue(published['lifecycle']['is_published_view'])
            self.assertEqual(published['calendar']['version']['id'],vid)
            self.assertIsNone(client.get(f'/api/business/months/{mid}?kind=V2').json()['calendar'])
        with self.engine.begin() as conn:
            from sqlalchemy.exc import IntegrityError
            with self.assertRaises(IntegrityError):conn.exec_driver_sql('DELETE FROM v1_publications')
