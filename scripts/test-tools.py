#!/usr/bin/env python3
"""Regression tests for tool archive selection without network access."""
import hashlib
import io
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FASTFETCH_SUM = "44bb19f0db710b85bfc321e901e650e1af90d2a40615fc593bda5b7bbcfceae5"


class ToolInstallerTest(unittest.TestCase):
    def run_fixture(self, members, valid_checksum=True):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        bin_dir = root / "bin"
        bin_dir.mkdir()
        home = root / "home"
        home.mkdir()
        archive = root / "fixture.tar.gz"
        executable = b'#!/bin/sh\nif [ "${1:-}" = --version ]; then echo "fastfetch test"; else echo FASTFETCH_WORKS; fi\n'
        with tarfile.open(archive, "w:gz") as tar:
            for name in members:
                data = executable if name.endswith("/usr/bin/fastfetch") else b"completion"
                info = tarfile.TarInfo(name)
                info.size = len(data)
                info.mode = 0o755
                tar.addfile(info, io.BytesIO(data))
        checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
        if not valid_checksum:
            checksum = "0" * 64
        tools = (ROOT / "rootfs/usr/bin/tools").read_text().replace(FASTFETCH_SUM, checksum)
        (bin_dir / "tools").write_text(tools)
        (bin_dir / "fastfetch").write_text((ROOT / "rootfs/usr/bin/fastfetch").read_text())
        (bin_dir / "id").write_text("#!/bin/sh\necho 1000\n")
        (bin_dir / "curl").write_text('#!/bin/sh\nwhile [ "$#" -gt 0 ]; do\n if [ "$1" = -o ]; then cp "$LCZ_FIXTURE" "$2"; exit; fi\n shift\ndone\nexit 1\n')
        for f in bin_dir.iterdir():
            f.chmod(0o755)
        if os.environ.get("LCZ_TEST_BUSYBOX"):
            busybox = Path(os.environ["LCZ_TEST_BUSYBOX"]).resolve()
            for name in ("tar", "awk", "sha256sum"):
                (bin_dir / name).symlink_to(busybox)
        env = dict(os.environ, HOME=str(home), LCZ_FIXTURE=str(archive),
                   PATH=str(bin_dir) + os.pathsep + os.environ["PATH"])
        result = subprocess.run(["fastfetch"], input="y\n", text=True, capture_output=True, env=env)
        return result, home

    def test_completion_and_executable(self):
        result, home = self.run_fixture([
            "fastfetch-linux-amd64-polyfilled/usr/bin/fastfetch",
            "fastfetch-linux-amd64-polyfilled/usr/share/bash-completion/completions/fastfetch",
        ])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("FASTFETCH_WORKS", result.stdout)
        self.assertTrue((home / ".local/bin/fastfetch").is_file())

    def test_ambiguous_executable(self):
        result, home = self.run_fixture([
            "one/usr/bin/fastfetch", "two/usr/bin/fastfetch",
        ])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Could not identify", result.stderr)
        self.assertFalse((home / ".local/bin/fastfetch").exists())

    def test_bad_checksum(self):
        result, home = self.run_fixture(["pkg/usr/bin/fastfetch"], False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("checksum mismatch", result.stderr)
        self.assertFalse((home / ".local/bin/fastfetch").exists())


if __name__ == "__main__":
    unittest.main()
