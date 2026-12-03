"""Real SQLite recovery, solver, replacement and rollback; never the live database."""
from datetime import date
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from tests.test_v50 import DBCase, ASOF
from autoshift5 import models as m, business as b
from autoshift5.business_api import Approval, Swap, Reopen
from autoshift5.db import revision
from autoshift5.domain import Conflict
from autoshift5.repository import snapshot, codes_for
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.reopening import preview, reopen
from autoshift5.schedule_sources import current_recovery as current
from autoshift5.publications import publish
from autoshift5.schemas import JobInput, Revision
from autoshift5.worker import execute


class ReopeningTests(DBCase):
    def prepare(self):
        data, codes, mid = self.seed()
        with self.service.sessions.begin() as s:
            v = save_version(s, mid, snapshot(s, mid), codes, validate_month(data, codes).to_dict(), source='REPAIR')
            vid = v.id
            base = s.get(m.PlanningMonth, mid).baseline_version_id
        publish(self.service, mid, Revision(revision=1))
        b.approve(self.service, mid, Approval(revision=1, actor='Original approver'))
        b.swap(self.service, mid, self.swap_payload(), True)
        return codes, mid, vid, base

    def swap_payload(self, rev=2, op=1):
        return Swap(revision=rev, operational_revision=op, direct_edit=True,
            edits=[dict(employee_id=7, day='2028-01-01', code='OFF'),
                   dict(employee_id=10, day='2028-01-01', code='2')])

    def test_preview_readonly_clone_official_v1_preserve_all_history_and_require_repair(self):
        codes, mid, vid, base = self.prepare()
        p = preview(self.service, mid)
        self.assertEqual(p['changed_cells'], 2)
        with self.service.sessions() as s:
            self.assertEqual(revision(s), 3)
            self.assertIsNotNone(s.get(m.BusinessSchedule, mid).approved_at)
        result = reopen(self.service, mid, Reopen(**p))
        with self.service.sessions() as s:
            row = s.get(m.BusinessSchedule, mid)
            self.assertIsNone(row.approved_at)
            self.assertEqual(row.revision, 3)
            self.assertEqual(row.v0_id, base)
            self.assertEqual(codes_for(s, row.v1_id), codes)
            self.assertEqual(codes_for(s, vid), codes)
            self.assertEqual(s.get(m.ScheduleVersion, vid).status, 'PUBLISHED')
            self.assertEqual(s.get(m.PlanningMonth, mid).current_version_id, vid)
            recovery = current(s, mid)
            archived = {(i, date.fromisoformat(d)): c for i, d, c in recovery.operational_snapshot}
            self.assertEqual(archived, b.operational_codes(s, mid))
            self.assertNotEqual(archived, codes)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.SwapLog)), 1)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.V1Publication)), 1)
            old = s.get(m.InputSnapshot, s.get(m.ScheduleVersion, vid).snapshot_id)
            clone = s.get(m.InputSnapshot, s.get(m.ScheduleVersion, row.v1_id).snapshot_id)
            self.assertEqual((old.payload, old.work_policy), (clone.payload, clone.work_policy))
        with self.assertRaises(Conflict): b.approve(self.service, mid, Approval(revision=4, actor='New approver'))
        with self.assertRaises(Conflict): publish(self.service, mid, Revision(revision=4))
        with self.assertRaises(Conflict): b.swap(self.service, mid, self.swap_payload(4, 3), True)
        self.assertEqual(reopen(self.service, mid, Reopen(**p))['draft_version_id'], result['draft_version_id'])
        with self.service.sessions() as s:
            self.assertEqual(revision(s), 4)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.V1Reopen)), 1)

    def test_real_repair_refinalization_resets_every_v2_cell_and_stays_idempotent(self):
        codes, mid, vid, _ = self.prepare()
        result = reopen(self.service, mid, Reopen(**preview(self.service, mid)))
        job = self.service.enqueue(JobInput(revision=4, mode='REPAIR', month_id=mid,
            as_of=ASOF, budget=8, repair_balance=False))
        self.assertEqual(job['options']['baseline_version_id'], result['draft_version_id'])
        execute(self.engine, job['id'])
        outcome = self.service.job(job['id'])
        self.assertEqual(outcome['status'], 'SUCCEEDED', outcome['error'])
        new_vid = outcome['result']['version_ids'][0]
        result = b.approve(self.service, mid, Approval(revision=4, actor='New approver'))
        self.assertEqual(result['operational_revision'], 4)
        with self.service.sessions() as s:
            self.assertEqual(b.operational_codes(s, mid), codes_for(s, new_vid))
            self.assertEqual(b.operational_codes(s, mid), codes)
            record = s.scalar(select(m.V1Reopen))
            self.assertEqual(record.finalized_version_id, new_vid)
            self.assertIsNotNone(record.finalized_at)
            self.assertEqual(s.get(m.ScheduleVersion, vid).status, 'PUBLISHED')
        b.swap(self.service, mid, self.swap_payload(5, 4), True)
        b.approve(self.service, mid, Approval(revision=4, actor='Duplicate retry'))
        with self.service.sessions() as s:
            self.assertEqual(s.get(m.BusinessSchedule, mid).revision, 5)
            self.assertEqual(b.operational_codes(s, mid)[7, date(2028, 1, 1)], 'OFF')

    def test_stale_confirmation_rejected_without_changes(self):
        _, mid, _, _ = self.prepare()
        p = preview(self.service, mid)
        for field, value in [('revision', 1), ('operational_revision', 1), ('expected_v1_id', 'old')]:
            with self.assertRaises(Conflict): reopen(self.service, mid, Reopen(**{**p, field:value}))
        with self.service.sessions() as s:
            self.assertIsNotNone(s.get(m.BusinessSchedule, mid).approved_at)
            self.assertEqual(revision(s), 3)
            self.assertFalse(list(s.scalars(select(m.V1Reopen))))

    def test_database_protects_old_approval_and_archive(self):
        _, mid, _, _ = self.prepare()
        with self.engine.begin() as conn:
            with self.assertRaises(IntegrityError):
                conn.exec_driver_sql('UPDATE business_schedules SET approved_at=NULL, approved_by=NULL')
        reopen(self.service, mid, Reopen(**preview(self.service, mid)))
        with self.engine.begin() as conn:
            for sql in ['DELETE FROM v1_reopens', "UPDATE v1_reopens SET operational_snapshot='[]'",
                        "UPDATE schedule_versions SET source='changed' WHERE status='PUBLISHED'"]:
                with self.assertRaises(IntegrityError): conn.exec_driver_sql(sql)

    def test_failure_rolls_back_reopening_clone_revision_and_official_pointer(self):
        _, mid, vid, _ = self.prepare()
        with self.engine.begin() as conn:
            conn.exec_driver_sql("CREATE TRIGGER simulated_recovery_failure BEFORE INSERT ON v1_reopens BEGIN SELECT RAISE(ABORT,'test failure'); END")
        with self.assertRaises(IntegrityError): reopen(self.service, mid, Reopen(**preview(self.service, mid)))
        with self.service.sessions() as s:
            row=s.get(m.BusinessSchedule, mid)
            self.assertEqual(row.v1_id, vid)
            self.assertIsNotNone(row.approved_at)
            self.assertEqual(revision(s), 3)
            self.assertFalse(list(s.scalars(select(m.ScheduleVersion).where(m.ScheduleVersion.source=='REOPEN_BASE'))))

    def test_api_archives_logs_and_blocks_v2_while_reopened(self):
        _, mid, _, _ = self.prepare()
        from fastapi.testclient import TestClient
        from autoshift5.api import create_app
        with TestClient(create_app(self.path, start_workers=False)) as client:
            url=f'/api/business/months/{mid}'
            p=client.get(url+'/reopen-preview').json()
            result=client.post(url+'/reopen', json=p)
            self.assertEqual(result.status_code, 200, result.text)
            v1=client.get(url+'?kind=V1').json()
            self.assertTrue(v1['lifecycle']['reopened'])
            self.assertIsNone(client.get(url+'?kind=V2').json()['calendar'])
            logs=client.get(url+'/swaps').json()
            self.assertTrue(logs[0]['archived'])
            archive=client.get(url+'/recovery/'+v1['lifecycle']['recovery_history'][0]['id']).json()
            self.assertTrue(archive['operational_snapshot'])
