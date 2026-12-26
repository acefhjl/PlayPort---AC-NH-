# SPDX-License-Identifier: GPL-3.0-or-later
"""verify-ipa's path check: this machine's home and repository, but on a GitHub-hosted runner,
whose home prebuilt parts share, the repository alone."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("verify_paths", REPO / "build/verify-ipa.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)


class PathCheck(unittest.TestCase):
    def passes(self, content, runner):
        env = {"HOME": "/home/runner", "RUNNER_ENVIRONMENT": runner}
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, env), \
                patch.object(verify, "REPO", Path("/home/runner/work/app/app")), patch.object(verify, "check") as check:
            (Path(d) / "a.dll").write_bytes(content)
            verify.workstation_path_checks(Path(d))
            return check.call_args.args[0]

    def test_a_prebuilt_parts_runner_home_passes_on_a_hosted_runner_only(self):
        prebuilt = b"x/home/runner/work/llvm-mingw/llvm-mingw/libcxxabi/src/a.cpp"
        self.assertTrue(self.passes(prebuilt, "github-hosted"))
        self.assertFalse(self.passes(prebuilt, "self-hosted"))

    def test_the_repositorys_path_fails_everywhere(self):
        for runner in ("github-hosted", "self-hosted"):
            self.assertFalse(self.passes(b"x/home/runner/work/app/app/build/a.c", runner), runner)


if __name__ == "__main__":
    unittest.main()
