"""Source/runtime evidence cached only while its file-stat signature is unchanged."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from .domain import digest

ROOT=Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def _runtime():
    from importlib.metadata import version
    import sys
    return {'python':sys.version,'platform':sys.platform,**{name:version(name) for name in
        ('ortools','protobuf','openpyxl','sqlalchemy','pydantic')}}


def runtime_versions():return dict(_runtime())


@lru_cache(maxsize=2)
def _source_hashes(root,signature):
    return {name:sha256((Path(root)/name).read_bytes()).hexdigest() for name,_,_ in signature}


def application_sources(root=ROOT):
    root=Path(root).resolve()
    paths=sorted(p for folder in ('core','validator','autoshift5') for p in (root/folder).rglob('*.py'))
    signature=tuple((p.relative_to(root).as_posix(),p.stat().st_size,p.stat().st_mtime_ns) for p in paths)
    result=dict(_source_hashes(str(root),signature))
    result['_runtime_sha256']=digest(runtime_versions())
    return result
