#!/usr/bin/env python3
"""Offline launcher regression tests. No vendor downloads or disk operations."""
import os
from pathlib import Path
import pty
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "rootfs/usr/bin"


class LauncherTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.mock = self.home / "bin"
        self.mock.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), PATH=f"{self.mock}:{BIN}:{os.environ['PATH']}",
                        TERM="dumb", NO_COLOR="1", LCZ_NO_BANNER="1")

    def executable(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        path.chmod(0o755)

    def test_root_keeps_identity_and_codex_access(self):
        self.executable(self.mock / "id", "#!/bin/sh\nprintf '0\\n'\n")
        self.executable(self.mock / "codex", '#!/bin/sh\nprintf "arg=%s\\n" "$@"\n')
        result = subprocess.run(["lcz-install", "--launch", "codex"], env=self.env,
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Running as root", result.stdout)
        self.assertIn("arg=--sandbox\narg=danger-full-access", result.stdout)

    def test_claude_settings(self):
        self.executable(self.mock / "claude", '#!/bin/sh\nprintf "arg=%s\\n" "$@"\n')
        result = subprocess.run(["lcz-run-agent", "claude-code", "claude", "hello"],
                                env=self.env, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('arg={"sandbox":{"enabled":false}}', result.stdout)
        self.assertIn("arg=hello", result.stdout)

    def test_opencode_keeps_terminal_stderr(self):
        self.executable(self.home / ".opencode/bin/opencode",
                        '#!/bin/bash\n[[ -t 2 ]] && echo STDERR_IS_TTY\n')
        master, slave = pty.openpty()
        try:
            result = subprocess.run(["lcz-opencode"], env=self.env, stdout=subprocess.PIPE,
                                    stderr=slave, text=True, timeout=10)
            self.assertEqual(result.returncode, 0)
            self.assertIn("STDERR_IS_TTY", result.stdout)
        finally:
            os.close(master)
            os.close(slave)

    def test_dry_runs_do_not_install(self):
        for name in ("antigravity", "opencode", "kiro", "copilot", "freebuff", "cline",
                     "kilo", "codex", "claude-code", "qoder", "letta"):
            with self.subTest(name=name):
                result = subprocess.run(["lcz-install", "--dry-run", name], env=self.env,
                                        text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Agent:", result.stdout)
        self.assertFalse((self.home / ".local").exists())


if __name__ == "__main__":
    unittest.main()
