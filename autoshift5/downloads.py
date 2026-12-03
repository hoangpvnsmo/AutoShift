"""HTTP-generated files only; durable CLI exports and backups are untouched."""
from pathlib import Path
from time import time
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from .db import ROOT

DIRECTORY=ROOT/'artifacts'/'http_exports'


def directory():
    DIRECTORY.mkdir(parents=True,exist_ok=True)
    return DIRECTORY


def discard_expired():
    # Only this dedicated directory is managed. A failed/interrupted response
    # may leave its unique generated file behind; never follow links elsewhere.
    if not DIRECTORY.exists():return
    for path in DIRECTORY.glob('*.xlsx'):
        if path.is_symlink() or path.resolve().parent!=DIRECTORY.resolve():continue
        if path.stat().st_mtime<time()-86400:path.unlink(missing_ok=True)


def response(path,*,filename=None):
    path=Path(path).resolve()
    if path.parent!=directory().resolve():raise ValueError('HTTP export phải nằm trong thư mục tạm riêng.')
    return FileResponse(path,filename=filename or path.name,
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        background=BackgroundTask(path.unlink,missing_ok=True))
