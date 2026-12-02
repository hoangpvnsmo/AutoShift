"""Back up, migrate and verify existing tables through the shared use case."""
import json
from autoshift5.db import ROOT,DEFAULT_DB
from autoshift5.migration_service import inventory,upgrade_database


def main():
    report=upgrade_database(DEFAULT_DB)
    path=ROOT/'artifacts'/'business_upgrade'/'production-migration.json';path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))


if __name__=='__main__':main()
