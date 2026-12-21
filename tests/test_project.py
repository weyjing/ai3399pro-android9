import hashlib
from pathlib import Path
import re
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Project(unittest.TestCase):
    def test_image(self):
        verify = runpy.run_path(str(ROOT / 'tools/verify-firmware.py'))['verify']
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'sample'
            data = b'RKFW1234'
            digest = hashlib.sha256(data).hexdigest()
            for content in (data, data[:-1], b'RKFW1235', b'xxxx1234'):
                p.write_bytes(content)
                self.assertEqual(verify(p, digest), content == data)
            self.assertFalse(verify(p, hashlib.sha256(content).hexdigest()))

    def test_versions(self):
        checksum = runpy.run_path(str(ROOT / 'tools/verify-firmware.py'))['checksum']
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in ('old', 'new'):
                folder = root / ('v-' + name)
                folder.mkdir()
                digest = hashlib.sha256(name.encode()).hexdigest()
                (folder / 'SHA256SUMS').write_text(f'{digest}  {name}.img')
            for name in ('old', 'new'):
                self.assertEqual(checksum(name + '.img', root),
                                 hashlib.sha256(name.encode()).hexdigest())
            with self.assertRaises(ValueError):
                checksum('missing.img', root)
            (folder / 'SHA256SUMS').write_text(f'{digest}  old.img')
            with self.assertRaises(ValueError):
                checksum('old.img', root)
            (folder / 'SHA256SUMS').write_text('bad  old.img')
            with self.assertRaises(ValueError):
                checksum('old.img', root)

    def test_index(self):
        firmware = ROOT / 'firmware'
        index = (firmware / 'README.md').read_text()
        versions = list(firmware.glob('v*/SHA256SUMS'))
        self.assertTrue(versions)
        for manifest in versions:
            folder = manifest.parent
            self.assertIn(folder.name + '/README.md', index)
            notes = (folder / 'README.md').read_text()
            digest, filename = manifest.read_text().split()
            self.assertRegex(digest, r'^[0-9a-f]{64}$')
            for item in (digest, filename, (folder / 'VERIFIED').read_text().strip()):
                self.assertIn(item, notes)

    def test_docs(self):
        for page in ROOT.rglob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)', page.read_text()):
                if not target.startswith('https://'):
                    self.assertTrue((page.parent / target).is_file(), target)
        changes = (ROOT / 'docs/changes.md').read_text()
        self.assertEqual(re.findall(r'^### (\d+) ·', changes, re.M),
                         [f'{n:02}' for n in range(1, 30)])
