"""Apply frozen migration DDL without sqlite executescript's implicit commit."""
from pathlib import Path
from sqlite3 import complete_statement


def apply_schema(connection, version):
    pending=''
    for line in Path(__file__).with_name('schema_'+version+'.sql').read_text(encoding='utf-8').splitlines(keepends=True):
        pending+=line
        if complete_statement(pending):
            connection.exec_driver_sql(pending)
            pending=''
    if pending.strip():raise ValueError('Incomplete migration DDL: '+version)
