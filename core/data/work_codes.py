"""Agreed base credits. Order is the persisted full-code solver encoding."""
from types import MappingProxyType

WORK_CREDIT=MappingProxyType({'1':1,'2':1,'3':1,'OFF':0,'CT':1,'DT':1,'BKD':0,'T':1})
CODES=tuple(WORK_CREDIT)
