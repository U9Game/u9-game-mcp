"""Keep both public Skills, downloadable ZIPs and copyable prompts in sync."""
import hashlib
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = 'u9-game-dev'
SOURCE = ROOT / 'skills' / SKILL


class SkillBundleTests(unittest.TestCase):
    def test_compatibility_release_matches_u9_and_both_guides(self):
        def version(path):
            spec = (path / 'SKILL.md').read_text('utf8')
            self.assertIn('name: ' + path.name + '\n', spec)
            return re.search(r'^  version: "([0-9.]+)"', spec, re.MULTILINE).group(1)

        legacy = SOURCE.parent / 'uten-game-dev'
        release = version(SOURCE)
        self.assertEqual(version(legacy), release)
        current_zip = SOURCE.parent / f'{SKILL}-v{release}.zip'
        legacy_zip = SOURCE.parent / f'{legacy.name}-v{release}.zip'
        with ZipFile(current_zip) as current, ZipFile(legacy_zip) as archive:
            self.assertCountEqual(archive.namelist(), [
                legacy.name + '/' + name.split('/', 1)[1] for name in current.namelist()
            ])
            for name in archive.namelist():
                self.assertEqual(archive.read(name), (legacy.parent / name).read_bytes(), name)
        for document in ('README.md', 'README.zh-CN.md'):
            guide = (ROOT / document).read_text('utf8')
            self.assertIn('skills/' + legacy_zip.name, guide)
            self.assertIn(hashlib.sha256(legacy_zip.read_bytes()).hexdigest(), guide)

    def test_release_matches_source_and_instructions(self):
        spec = (SOURCE / 'SKILL.md').read_text('utf8')
        self.assertIn('name: ' + SKILL + '\n', spec)
        version = re.search(r'^  version: "([0-9.]+)"', spec, re.MULTILINE).group(1)
        archive = SOURCE.parent / f'{SKILL}-v{version}.zip'
        prompt = (SOURCE / 'agents/openai.yaml').read_text('utf8')
        self.assertIn('$' + SKILL + ' ', prompt)
        snippet = (SOURCE.parent / 'AGENTS.snippet.md').read_text('utf8').strip()
        self.assertIn(f'.agents/skills/{SKILL}/SKILL.md', snippet)
        expected = {
            p.relative_to(SOURCE.parent).as_posix() for p in SOURCE.rglob('*')
            if p.is_file() and p.suffix in {'.py', '.md', '.yaml'}
        }
        with ZipFile(archive) as bundle:
            self.assertCountEqual(bundle.namelist(), expected)
            for name in expected:
                self.assertEqual(bundle.read(name), (SOURCE.parent / name).read_bytes())
        for document in ['README.md', 'README.zh-CN.md']:
            readme = (ROOT / document).read_text('utf8')
            install = next(block for block in re.findall(r'```text\n(.*?)\n```', readme, re.DOTALL)
                           if 'SHA-256' in block)
            self.assertIn(archive.name, install)
            self.assertIn(hashlib.sha256(archive.read_bytes()).hexdigest(), install)
            self.assertNotRegex(install, r'(?i)uten')
            for name in expected:
                self.assertIn(name, install)


if __name__ == '__main__':
    unittest.main()
