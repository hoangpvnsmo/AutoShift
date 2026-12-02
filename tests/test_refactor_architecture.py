"""Dependency direction and provenance invalidation, not file-count assertions."""
import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from scripts.audit_project import module_graph
from autoshift5 import provenance
from autoshift5.db import ROOT


class ArchitectureTests(unittest.TestCase):
    def test_application_dependencies_have_no_cycles_including_lazy_imports(self):
        graph=module_graph(ROOT)
        self.assertEqual(graph['cycles'],[])
        forbidden={'autoshift5.services','autoshift5.business','autoshift5.admin_support','autoshift5.overtime','autoshift5.version_service'}
        for module in ('autoshift5.repository','autoshift5.input_data','autoshift5.schedule_sources'):
            self.assertFalse(set(graph['edges'].get(module,[]))&forbidden,module)

    def test_source_cache_reuses_hashes_and_invalidates_when_source_changes(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            for folder in ('core','validator','autoshift5'):
                (root/folder).mkdir();(root/folder/'sample.py').write_text('VALUE=1\n',encoding='utf-8')
            provenance._source_hashes.cache_clear()
            with patch('autoshift5.provenance.sha256',wraps=hashlib.sha256) as hashed:
                first=provenance.application_sources(root);self.assertEqual(hashed.call_count,3)
                second=provenance.application_sources(root);self.assertEqual(first,second);self.assertEqual(hashed.call_count,3)
                first['core/sample.py']='caller modification'
                self.assertNotEqual(provenance.application_sources(root)['core/sample.py'],first['core/sample.py'])
                (root/'core/sample.py').write_text('VALUE=2\n# changed\n',encoding='utf-8')
                third=provenance.application_sources(root)
                self.assertNotEqual(second['core/sample.py'],third['core/sample.py']);self.assertEqual(hashed.call_count,6)
