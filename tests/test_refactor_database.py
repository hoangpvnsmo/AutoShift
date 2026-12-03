"""Canonical pointers, read-only GET, historical migration and relational guards."""
import sqlite3
from contextlib import closing
from pathlib import Path
from sqlalchemy import select,func
from sqlalchemy.exc import IntegrityError
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from tests.test_v50 import DBCase,fixture,seed_month
from autoshift5 import models as m,business as b
from autoshift5.repository import snapshot, codes_for
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.business_api import Approval
from autoshift5.api import create_app
from autoshift5.db import ROOT,make_engine,initialize,revision
from autoshift5.migration_service import inventory,upgrade_database
from autoshift5.services import Service


class RefactorDatabaseTests(DBCase):
    def test_all_business_gets_leave_empty_lifecycle_and_revision_unchanged(self):
        _,_,mid=self.seed()
        with TestClient(create_app(self.path,start_workers=False)) as c:
            for path in (f'/api/business/months/{mid}?kind=V0',f'/api/business/months/{mid}?kind=V1','/api/business/years/2028',f'/api/business/months/{mid}/export?kind=V0'):
                response=c.get(path);self.assertEqual(response.status_code,200,(path,response.content[:200]))
        with self.service.sessions() as s:
            self.assertEqual(revision(s),1)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.BusinessSchedule)),0)

    def test_v0_property_is_derived_and_cannot_be_assigned(self):
        _,_,mid=self.seed()
        with self.service.sessions.begin() as s:
            row=b.lifecycle(s,mid);self.assertEqual(row.v0_id,s.get(m.PlanningMonth,mid).baseline_version_id)
            with self.assertRaises(AttributeError):row.v0_id='independent-pointer'
        with self.engine.connect() as c:self.assertNotIn('v0_id',{r[1] for r in c.exec_driver_sql('PRAGMA table_info(business_schedules)')})

    def test_cross_month_references_rejected_in_database(self):
        _,_,jan=self.seed()
        with self.service.sessions.begin() as s:
            fd,fc=fixture(2028,2);feb=seed_month(s,fd,fc);wrong=s.get(m.PlanningMonth,feb).baseline_version_id
        with self.assertRaises(IntegrityError),self.service.sessions.begin() as s:
            s.get(m.PlanningMonth,jan).baseline_version_id=wrong;s.flush()
        with self.assertRaises(IntegrityError),self.service.sessions.begin() as s:
            row=b.lifecycle(s,jan);row.v1_id=wrong;s.flush()

    def legacy(self):
        path=Path(self.tmp.name)/'old.db';cfg=Config(str(ROOT/'alembic.ini'));cfg.attributes['db_path']=path
        command.upgrade(cfg,'0008');engine=make_engine(path);initialize(engine);self.addCleanup(engine.dispose)
        service=Service(engine);data,codes=fixture()
        with service.sessions.begin() as s:
            mid=seed_month(s,data,codes);v=save_version(s,mid,snapshot(s,mid),codes,validate_month(data,codes).to_dict(),source='REPAIR')
            original=v.id;s.flush()
            s.connection().exec_driver_sql('UPDATE business_schedules SET v0_id=(SELECT baseline_version_id FROM planning_months WHERE id=month_id)')
        b.approve(service,mid,Approval(revision=1,actor='Test approver'))
        return path,engine,service,mid,original,codes

    def test_upgrade_with_official_v1_v2_keeps_every_legacy_row(self):
        path,engine,service,mid,vid,codes=self.legacy();before=inventory(path)
        report=upgrade_database(path,backup_directory=Path(self.tmp.name)/'backups')
        self.assertTrue(Path(report['backup']).is_file());self.assertEqual(report['removed_derived_columns'],['business_schedules.v0_id'])
        after=inventory(path);projection={name:[c for c in item['columns'] if c in after[name]['columns']] for name,item in before.items()}
        self.assertEqual(inventory(report['backup'],projection),inventory(path,projection))
        with service.sessions() as s:
            self.assertEqual(codes_for(s,vid),codes);self.assertEqual(b.operational_codes(s,mid),codes)
            self.assertEqual(s.get(m.BusinessSchedule,mid).v1_id,vid);self.assertEqual(revision(s),2)
        with engine.connect() as c:
            self.assertEqual(c.exec_driver_sql('PRAGMA foreign_keys').scalar(),1)
            self.assertEqual(c.exec_driver_sql('PRAGMA integrity_check').scalar(),'ok')
            self.assertEqual(c.exec_driver_sql('PRAGMA foreign_key_check').fetchall(),[])

    def test_conflicting_legacy_v0_refuses_upgrade_and_preserves_schema(self):
        path,engine,service,mid,vid,_=self.legacy()
        with engine.begin() as c:c.exec_driver_sql('UPDATE business_schedules SET v0_id=? WHERE month_id=?',(vid,mid))
        with self.assertRaisesRegex(RuntimeError,'V0 pointers disagree'):
            upgrade_database(path,backup_directory=Path(self.tmp.name)/'backups')
        with closing(sqlite3.connect(path)) as c:
            self.assertEqual(c.execute('SELECT version_num FROM alembic_version').fetchone()[0],'0008')
            self.assertIn('v0_id',{r[1] for r in c.execute('PRAGMA table_info(business_schedules)')})
        self.assertEqual(len(list((Path(self.tmp.name)/'backups').glob('*.db'))),1)

    def test_historical_first_migration_is_frozen_and_upgrade_is_repeatable(self):
        path=Path(self.tmp.name)/'first.db';cfg=Config(str(ROOT/'alembic.ini'));cfg.attributes['db_path']=path
        command.upgrade(cfg,'0001')
        with closing(sqlite3.connect(path)) as c:self.assertIsNone(c.execute("SELECT name FROM sqlite_master WHERE name='business_schedules'").fetchone())
        first=upgrade_database(path,backup_directory=Path(self.tmp.name)/'backups')
        second=upgrade_database(path,backup_directory=Path(self.tmp.name)/'backups')
        self.assertEqual(first['schema'],'0009');self.assertIsNone(second['backup'])
