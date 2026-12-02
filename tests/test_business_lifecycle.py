"""Integration tests on SQLite and the real independent Validator."""
from datetime import date
from sqlalchemy import select, text
from tests.test_v50 import DBCase, fixture, seed_month
from autoshift5 import models as m, business as b
from autoshift5.business_api import Approval, Swap
from autoshift5.db import revision
from autoshift5.repository import snapshot, codes_for, load_month
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.domain import Conflict


class BusinessTests(DBCase):
    def test_valid_local_swap_cannot_break_published_next_month_carry(self):
        _,codes,mid,_=self.prepare()
        b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        with self.service.sessions.begin() as s:
            data,nc=fixture(2028,2);nxt=seed_month(s,data,nc)
            snap=snapshot(s,nxt);save_version(s,nxt,snap,nc,validate_month(data,nc).to_dict(),source='REPAIR')
        b.approve(self.service,nxt,Approval(revision=2,actor='Leader'))
        p=Swap(revision=3,operational_revision=1,actor='Operator',consent=[7,8,10,11],edits=[dict(employee_id=i,day='2028-01-31',code='OFF' if i in (7,8) else '2') for i in (7,8,10,11)])
        result=b.swap(self.service,mid,p)['validation']
        self.assertFalse(result['report']['errors'])
        self.assertIn('boundary_error',result)
        self.assertFalse(result['valid'])
        with self.assertRaises(Conflict):b.swap(self.service,mid,p,True)
        with self.service.sessions() as s:self.assertEqual(b.operational_codes(s,mid),codes)

    def test_check_grid_respects_configured_demand_leaders_and_carry(self):
        from copy import deepcopy
        from dataclasses import replace
        data,codes=fixture()
        rules=deepcopy(data.rules);rules['credit_policy']['demand_staff_per_shift']={'1':4,'2':4,'3':4}
        checks=b.check_grid(replace(data,rules=rules),codes,(),None)['checks']
        self.assertEqual(checks[0]['cells'][0]['required_value'],4)
        self.assertEqual(checks[0]['cells'][0]['status'],'FAIL')
        people=tuple(replace(e,is_leader=False) for e in data.employees)
        checks=b.check_grid(replace(data,employees=people),codes,(),None)['checks']
        self.assertEqual(checks[3]['cells'][0]['actual_value'],0)
        self.assertEqual(checks[3]['cells'][0]['status'],'FAIL')
        history={k:'OFF' for k in data.previous}
        checks=b.check_grid(replace(data,previous=history),codes,(),None)['checks']
        self.assertEqual(checks[6]['cells'][0]['status'],'FAIL')

    def test_exact_night_ledger_example_6_5_is_not_operational_8_3(self):
        """Unit ledger fixture only: sparse counts test source selection, not staffing feasibility."""
        data,codes,mid,vid=self.prepare()
        from autoshift5.domain import now
        from uuid import uuid4
        with self.service.sessions.begin() as s:
            # Make an explicit immutable fixture version with the specified counts.
            snap=snapshot(s,mid)
            v=m.ScheduleVersion(id=str(uuid4()),month_id=mid,snapshot_id=snap.id,source='LEDGER_UNIT_FIXTURE',status='DRAFT',validation_status='NOT_VALIDATED',input_revision=1)
            s.add(v);s.flush()
            official={(e.id,d):('1' if e.id in (1,2) and d.day<=(6 if e.id==1 else 5) else 'OFF') for e in data.employees for d in __import__('core.data.calendar_utils',fromlist=['month_days']).month_days(2028,1)}
            s.add_all(m.Assignment(version_id=v.id,employee_id=i,day=d,code=c) for (i,d),c in official.items());s.flush()
            row=b.lifecycle(s,mid);row.v1_id=v.id;row.approved_at=now();row.approved_by='Unit fixture';row.revision=1
            operational={key:('1' if key[0] in (1,2) and key[1].day<=(8 if key[0]==1 else 3) else 'OFF') for key in official}
            s.add_all(m.OperationalAssignment(month_id=mid,employee_id=i,day=d,code=c) for (i,d),c in operational.items())
        with self.service.sessions() as s:
            _,selected=list(b.ledger_versions(s,2028,2))[0]
            stats=b.metrics(data,codes_for(s,selected))
            self.assertEqual([stats[i]['shift_1'] for i in (1,2)],[6,5])
            live=b.metrics(data,b.operational_codes(s,mid))
            self.assertEqual([live[i]['shift_1'] for i in (1,2)],[8,3])

    def test_december_to_january_boundary_uses_operational_tail(self):
        with self.service.sessions.begin() as s:
            dec,dc=fixture(2027,12);left=seed_month(s,dec,dc)
            jan,jc=fixture(2028,1);right=seed_month(s,jan,jc)
            snap=snapshot(s,left);save_version(s,left,snap,dc,validate_month(dec,dc).to_dict(),source='REPAIR')
        b.approve(self.service,left,Approval(revision=1,actor='Leader'))
        with self.service.sessions() as s:
            loaded,_=load_month(s,right)
            self.assertEqual(b.hard_history_days(loaded),5)
            tail=b.operational_codes(s,left)
            for e in jan.employees:
                for day in range(27,32):self.assertEqual(loaded.previous[e.id,date(2027,12,day)],tail[e.id,date(2027,12,day)])

    def test_backend_api_refresh_persists_and_year_metrics_ignore_v2(self):
        _,_,mid,_=self.prepare()
        from fastapi.testclient import TestClient
        from autoshift5.api import create_app
        with TestClient(create_app(self.path,start_workers=False)) as client:
            self.assertEqual(client.post(f'/api/business/months/{mid}/approve',json={'revision':1,'actor':'Leader'}).status_code,200)
            p=self.proposal(mid).model_dump(mode='json')
            self.assertEqual(client.post(f'/api/business/months/{mid}/swap-preview',json=p).status_code,200)
            before=client.get('/api/business/years/2028').json()
            self.assertEqual(client.post(f'/api/business/months/{mid}/swap',json=p).status_code,200)
            after=client.get('/api/business/years/2028').json()
            self.assertEqual(before,after)
            refreshed=client.get(f'/api/business/months/{mid}?kind=V2').json()
            self.assertEqual(refreshed['lifecycle']['revision'],2)
            self.assertEqual(len(refreshed['checks']),9)
            self.assertEqual(client.post(f'/api/business/months/{mid}/swap',json=p).status_code,409)

    def test_failed_transaction_rolls_back_assignments_revision_and_audit(self):
        _,codes,mid,_=self.prepare();b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        with self.engine.begin() as conn:
            conn.exec_driver_sql("CREATE TRIGGER simulate_disk_error BEFORE INSERT ON swap_logs BEGIN SELECT RAISE(ABORT,'test failure'); END")
        from sqlalchemy.exc import IntegrityError
        with self.assertRaises(IntegrityError):b.swap(self.service,mid,self.proposal(mid),True)
        with self.service.sessions() as s:
            self.assertEqual(b.operational_codes(s,mid),codes)
            self.assertEqual(s.get(m.BusinessSchedule,mid).revision,1)
            self.assertEqual(revision(s),2)
            self.assertFalse(s.scalars(select(m.SwapLog)).all())

    def prepare(self):
        data,codes,mid=self.seed()
        with self.service.sessions.begin() as s:
            snap=snapshot(s,mid)
            version=save_version(s,mid,snap,codes,validate_month(data,codes).to_dict(),source='REPAIR')
            vid=version.id
        return data,codes,mid,vid

    def proposal(self,mid,rev=2,op=1,edits=None):
        return Swap(revision=rev,operational_revision=op,actor='Test operator',consent=[7,10],edits=edits or [dict(employee_id=7,day='2028-01-01',code='OFF'),dict(employee_id=10,day='2028-01-01',code='2')])

    def test_approval_swap_idempotency_and_ledger_isolation(self):
        data,codes,mid,vid=self.prepare()
        b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        result=b.swap(self.service,mid,self.proposal(mid),True)
        self.assertTrue(result['committed'])
        with self.service.sessions() as s:
            row=s.get(m.BusinessSchedule,mid)
            self.assertEqual(codes_for(s,row.v1_id),codes)
            self.assertEqual(codes_for(s,row.v0_id),codes)
            self.assertNotEqual(b.operational_codes(s,mid),codes)
            chosen=list(b.ledger_versions(s,2028,2))
            self.assertEqual(chosen[0][1],vid)
            self.assertEqual(b.metrics(data,codes_for(s,chosen[0][1])),b.metrics(data,codes))
        b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        with self.service.sessions() as s:
            self.assertEqual(s.get(m.BusinessSchedule,mid).revision,2)
            self.assertEqual(b.operational_codes(s,mid)[10,date(2028,1,1)],'2')

    def test_invalid_proposal_and_stale_revision_leave_no_writes(self):
        _,codes,mid,_=self.prepare();b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        p=self.proposal(mid,edits=[dict(employee_id=7,day='2028-01-01',code='OFF')])
        self.assertFalse(b.swap(self.service,mid,p)['validation']['valid'])
        with self.assertRaises(Conflict):b.swap(self.service,mid,p,True)
        with self.service.sessions() as s:
            self.assertEqual(b.operational_codes(s,mid),codes);self.assertEqual(revision(s),2)
            self.assertEqual(len(s.scalars(select(m.SwapLog)).all()),0)
        b.swap(self.service,mid,self.proposal(mid),True)
        with self.assertRaises(Conflict): b.swap(self.service,mid,self.proposal(mid),True)

    def test_four_cell_swap_and_boundary_reads_v2(self):
        _,_,mid,_=self.prepare()
        with self.service.sessions.begin() as s:
            data,codes=fixture(2028,2);nxt=seed_month(s,data,codes)
        b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        p=self.proposal(mid,edits=[dict(employee_id=7,day='2028-01-01',code='OFF'),dict(employee_id=10,day='2028-01-01',code='2'),dict(employee_id=7,day='2028-01-04',code='2'),dict(employee_id=10,day='2028-01-04',code='OFF')])
        result=b.swap(self.service,mid,p,True)
        self.assertEqual(len(result['validation']['changes']),4)
        with self.service.sessions() as s:
            self.assertTrue(s.get(m.BusinessSchedule,nxt).boundary_dirty)
            history,_=load_month(s,nxt)
            operational=b.operational_codes(s,mid)
            for key in history.previous:
                if key in operational:self.assertEqual(history.previous[key],operational[key])

    def test_approved_v1_cannot_be_replaced_and_missing_carry_is_na(self):
        data,codes,mid,_=self.prepare();b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        with self.service.sessions.begin() as s:
            with self.assertRaises(Conflict):b.approved_guard(s,mid)
        from dataclasses import replace
        result=b.check_grid(replace(data,previous={}),codes,(),None)
        self.assertTrue(all(r['cells'][0]['status']=='NA' for r in result['checks'][6:]))
        self.assertEqual(len(result['checks']),9)

    def test_migration_keeps_legacy_approval_unknown(self):
        _,_,mid=self.seed()
        from alembic.config import Config
        from alembic import command
        config=Config('alembic.ini');config.attributes['db_path']=self.path
        command.upgrade(config,'head')
        with self.service.sessions() as s:
            row=s.get(m.BusinessSchedule,mid)
            self.assertIsNotNone(row.v0_id);self.assertIsNone(row.v1_id)
            self.assertIsNone(row.approved_at)
