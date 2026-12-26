"""Stdlib-only tests: python3 -m unittest discover -s tests"""
import json
import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import stack  # noqa: E402


def hw(ram, termux=False):
    return {"os": "darwin", "arch": "arm64", "cpus": 8, "ram_gb": ram, "gpu": "x", "is_termux": termux}


class RecommendTests(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(stack.recommend_models(hw(8, termux=True))[0]["ollama"], "qwen2.5:1.5b")
        self.assertEqual(stack.recommend_models(hw(16))[0]["ollama"], "qwen2.5:7b")
        self.assertEqual(stack.recommend_models(hw(24))[0]["ollama"], "qwen3:14b")
        self.assertEqual(stack.recommend_models(hw(64))[0]["ollama"], "qwen3:32b")

    def test_no_32b_on_24gb(self):
        names = [r["ollama"] for r in stack.recommend_models(hw(24))]
        self.assertNotIn("qwen3:32b", names)
        self.assertIn("qwen3:32b", [r["ollama"] for r in stack.recommend_models(hw(32))])

    def test_gguf_family_matches_ollama(self):
        for ram in (24, 32, 64):
            for r in stack.recommend_models(hw(ram)):
                if r["ollama"].startswith("qwen3:"):
                    self.assertTrue(r["gguf"].startswith("Qwen3-"), r)


class BackgroundProcessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = stack.PID_DIR
        stack.PID_DIR = Path(self.tmp.name) / "pids"

    def tearDown(self):
        stack.PID_DIR = self.old
        self.tmp.cleanup()

    @unittest.skipIf(os.name == "nt", "POSIX permissions")
    def test_logs_and_dir_are_private(self):
        stack._start_bg("t", [sys.executable, "-c", "print('http://127.0.0.1:5050/#token=abc')"])
        time.sleep(0.5)
        self.assertEqual(stat.S_IMODE(stack.PID_DIR.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE((stack.PID_DIR / "t.log").stat().st_mode), 0o600)

    @unittest.skipIf(os.name == "nt", "POSIX process groups")
    def test_stop_kills_started_process(self):
        stack._start_bg("sleeper", [sys.executable, "-c", "import time; time.sleep(60)"])
        pid = json.loads((stack.PID_DIR / "sleeper.pid").read_text())["pid"]
        stack.cmd_stop(None)
        for _ in range(50):
            if subprocess.call(["ps", "-p", str(pid)], stdout=subprocess.DEVNULL) != 0:
                break
            time.sleep(0.1)
        else:
            self.fail("process still running")
        self.assertFalse((stack.PID_DIR / "sleeper.pid").exists())

    @unittest.skipIf(os.name == "nt", "POSIX")
    def test_stop_skips_reused_pid(self):
        # This PID is alive, but runs a different program from the one recorded.
        victim = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
        try:
            stack.PID_DIR.mkdir(parents=True)
            (stack.PID_DIR / "uta-api.pid").write_text(str(victim.pid))  # old plain format
            stack.cmd_stop(None)
            time.sleep(0.3)
            self.assertIsNone(victim.poll(), "unrelated process was killed")
        finally:
            victim.kill()
            victim.wait()


class InstalledLayoutTests(unittest.TestCase):
    def test_policy_command_works_from_install_dir(self):
        with tempfile.TemporaryDirectory() as d:
            for f in ("stack.py", "policy.py"):
                (Path(d) / f).write_text((ROOT / f).read_text(encoding="utf-8"), encoding="utf-8")
            env = dict(os.environ, HAYULA_STACK_HOME=str(Path(d) / "home"))
            out = subprocess.run([sys.executable, "-I", str(Path(d) / "stack.py"), "policy", "--check", "rm -rf /"],
                                 capture_output=True, text=True, env=env)
            self.assertEqual(out.returncode, 2, out.stderr)
            self.assertIn("DENY", out.stdout)

    def test_installers_ship_policy(self):
        self.assertIn("policy.py", (ROOT / "install.sh").read_text(encoding="utf-8"))
        self.assertIn("policy.py", (ROOT / "install.ps1").read_text(encoding="utf-8-sig"))
        self.assertIn("policy.py", (ROOT / "stack.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.saved = (stack.STACK_HOME, stack._download, stack.shutil.which, stack.subprocess.call,
                      stack.subprocess.check_output, stack._latest_stack_commit, stack._github_api)
        stack._latest_stack_commit = lambda: ""
        stack._github_api = lambda url, **k: self.fail(f"unexpected API call {url}")
        stack.STACK_HOME = Path(self.tmp.name)
        self.calls = []

    def tearDown(self):
        (stack.STACK_HOME, stack._download, stack.shutil.which, stack.subprocess.call,
         stack.subprocess.check_output, stack._latest_stack_commit, stack._github_api) = self.saved
        self.tmp.cleanup()

    def fake_hayula(self, installed, body, tag="v3.2.0"):
        stack.shutil.which = lambda name: "/bin/hayula" if name == "hayula" else None
        stack.subprocess.check_output = lambda *a, **k: f"Hayula Agents {installed}\n"
        stack._github_api = lambda url, **k: json.dumps({"tag_name": tag, "body": body}).encode()
        stack.subprocess.call = lambda cmd, *a, **k: self.calls.append(cmd) or 0

    def test_bad_download_keeps_current_cli(self):
        (stack.STACK_HOME / "stack.py").write_text("current")
        stack._download = lambda url, timeout=30: b"def broken(:\n"
        ok, msg = stack._update_stack_cli()
        self.assertFalse(ok)
        self.assertIn("does not compile", msg)
        self.assertEqual((stack.STACK_HOME / "stack.py").read_text(), "current")

    def test_cli_files_come_from_one_pinned_commit(self):
        sha = "b" * 40
        stack._latest_stack_commit = lambda: sha
        urls = []
        stack._download = lambda url, timeout=30: urls.append(url) or b"x = 1\n"
        ok, msg = stack._update_stack_cli()
        self.assertTrue(ok, msg)
        self.assertEqual(urls, [f"{stack.RAW_ROOT}/{sha}/stack.py", f"{stack.RAW_ROOT}/{sha}/policy.py"])
        self.assertEqual((stack.STACK_HOME / "installed-commit").read_text().strip(), sha)

    def test_cli_same_commit_downloads_nothing(self):
        sha = "c" * 40
        for f in ("stack.py", "policy.py"):
            (stack.STACK_HOME / f).write_text("x = 1\n")
        (stack.STACK_HOME / "installed-commit").write_text(sha)
        stack._latest_stack_commit = lambda: sha
        stack._download = lambda url, timeout=30: self.fail("should not download")
        ok, msg = stack._update_stack_cli()
        self.assertTrue(ok)
        self.assertIn("already up to date", msg)

    def test_cli_never_downgrades_on_stale_api(self):
        old, new = "d" * 40, "e" * 40
        (stack.STACK_HOME / "installed-commit").write_text(new)
        for f in ("stack.py", "policy.py"):
            (stack.STACK_HOME / f).write_text("current = 1\n")
        stack._latest_stack_commit = lambda: old  # API still reports the previous commit
        stack._github_api = lambda url, **k: json.dumps({"status": "behind"}).encode()
        stack._download = lambda url, timeout=30: self.fail("must not download an older commit")
        ok, msg = stack._update_stack_cli()
        self.assertTrue(ok)
        self.assertIn("kept eeeeeee", msg)
        self.assertEqual((stack.STACK_HOME / "installed-commit").read_text(), new)

    def test_cli_updates_when_newer(self):
        old, new = "d" * 40, "e" * 40
        (stack.STACK_HOME / "installed-commit").write_text(old)
        stack._latest_stack_commit = lambda: new
        stack._github_api = lambda url, **k: json.dumps({"status": "ahead"}).encode()
        stack._download = lambda url, timeout=30: b"x = 2\n"
        ok, msg = stack._update_stack_cli()
        self.assertTrue(ok)
        self.assertIn("ddddddd → eeeeeee", msg)

    def test_rate_limit_message(self):
        import email.message
        import urllib.error
        hdrs = email.message.Message()
        hdrs["x-ratelimit-remaining"] = "0"
        hdrs["x-ratelimit-reset"] = "1797805400"
        err = urllib.error.HTTPError("u", 403, "rate limit", hdrs, None)
        orig = stack.urllib.request.urlopen
        stack._github_api = self.saved[6]
        try:
            stack.urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(err)
            with self.assertRaises(RuntimeError) as cm:
                stack._github_api("https://api.github.com/x")
            self.assertIn("GITHUB_TOKEN", str(cm.exception))
        finally:
            stack.urllib.request.urlopen = orig

    def test_cli_falls_back_to_main_without_api(self):
        urls = []
        stack._download = lambda url, timeout=30: urls.append(url) or b"x = 1\n"
        ok, msg = stack._update_stack_cli()
        self.assertTrue(ok)
        self.assertTrue(all("/main/" in u for u in urls), urls)
        self.assertFalse((stack.STACK_HOME / "installed-commit").exists())

    def test_hayula_upgrade_uses_release_checksum(self):
        sha = "a" * 64
        self.fake_hayula("3.1.0", f"hayula update --ref v3.2.0 --sha256 {sha}")
        ok, _ = stack._update_hayula()
        self.assertTrue(ok)
        self.assertEqual(self.calls, [["/bin/hayula", "update", "--ref", "v3.2.0", "--sha256", sha]])

    def test_hayula_up_to_date_does_nothing(self):
        self.fake_hayula("3.2.0", "")
        ok, msg = stack._update_hayula()
        self.assertTrue(ok)
        self.assertIn("up to date", msg)
        self.assertEqual(self.calls, [])

    def test_hayula_without_checksum_is_not_installed(self):
        self.fake_hayula("3.1.0", "no hash here")
        ok, msg = stack._update_hayula()
        self.assertFalse(ok)
        self.assertIn("unverified", msg)
        self.assertEqual(self.calls, [])

    def test_failure_makes_update_exit_nonzero(self):
        orig = (stack._update_uta, stack._update_stack_cli, stack._update_hayula)
        try:
            stack._update_uta = lambda: (False, "boom")
            stack._update_stack_cli = lambda: (True, "ok")
            stack._update_hayula = lambda: (True, "ok")
            self.assertEqual(stack.cmd_update(None), 1)
        finally:
            stack._update_uta, stack._update_stack_cli, stack._update_hayula = orig

    def test_uta_non_git_https_zip_upgrade_and_skip(self):
        import io
        import zipfile

        uta_home = Path(self.tmp.name) / ".uta"
        uta_app = uta_home / "app"
        uta_app.mkdir(parents=True)
        (uta_app / "old.txt").write_text("old")

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("uta-main/uta.py", "print('new')\n")
        zip_bytes = buf.getvalue()

        sha = "f" * 40
        old_home = os.environ.get("UTA_HOME")
        os.environ["UTA_HOME"] = str(uta_home)
        stack._github_api = lambda url, **k: sha.encode("ascii")
        stack._download = lambda url, timeout=60: zip_bytes
        try:
            ok, msg = stack._update_uta()
            self.assertTrue(ok, msg)
            self.assertIn("updated via HTTPS", msg)
            self.assertTrue((uta_app / "uta.py").is_file())
            self.assertFalse((uta_app / "old.txt").exists())
            self.assertEqual((uta_app / stack.UTA_COMMIT_FILE).read_text().strip(), sha)

            stack._download = lambda url, timeout=60: self.fail("should skip when already at sha")
            ok2, msg2 = stack._update_uta()
            self.assertTrue(ok2)
            self.assertIn("already up to date", msg2)
        finally:
            if old_home is None:
                os.environ.pop("UTA_HOME", None)
            else:
                os.environ["UTA_HOME"] = old_home

    def test_hayula_edge_verifies_computed_sha256(self):
        import hashlib

        sha = "1" * 40
        payload = b"fake-tar-gz-bytes"
        expected_hash = hashlib.sha256(payload).hexdigest()
        stack.shutil.which = lambda name: "/bin/hayula" if name == "hayula" else None
        stack._github_api = lambda url, **k: sha.encode("ascii")
        stack._download = lambda url, timeout=60: payload
        stack.subprocess.call = lambda cmd: self.calls.append(cmd) or 0

        ok, msg = stack._update_hayula(edge=True)
        self.assertTrue(ok, msg)
        self.assertIn(f"main@{sha[:7]}", msg)
        self.assertEqual(self.calls, [["/bin/hayula", "update", "--ref", sha, "--sha256", expected_hash]])

        stack._download = lambda url, timeout=60: self.fail("should skip same edge commit")
        ok2, msg2 = stack._update_hayula(edge=True)
        self.assertTrue(ok2)
        self.assertIn("already up to date", msg2)

    def test_upgrade_alias_and_menu_option_10(self):
        out = subprocess.run([sys.executable, str(ROOT / "stack.py"), "upgrade", "--help"],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("--edge", out.stdout)
        src = (ROOT / "stack.py").read_text(encoding="utf-8")
        self.assertIn("10) 🔄 Update All", src)
        self.assertIn('"upgrade": cmd_update', src)

    def test_nabdh_service_and_discovery(self):
        self.assertIn("hayula_nabdh", stack.SERVICES)
        self.assertEqual(stack.SERVICES["hayula_nabdh"][2], 8777)
        nabdh_dir = Path(self.tmp.name) / "hayula-nabdh"
        nabdh_dir.mkdir()
        (nabdh_dir / "app.py").write_text("# stub\n", encoding="utf-8")
        old_env = os.environ.get("HAYULA_NABDH_DIR")
        os.environ["HAYULA_NABDH_DIR"] = str(nabdh_dir)
        stack.shutil.which = lambda _name: None
        try:
            local_cmd = stack._find_nabdh_cmd(lan=False, port=8777)
            self.assertIsNotNone(local_cmd)
            self.assertIn("127.0.0.1", local_cmd)
            self.assertNotIn("0.0.0.0", local_cmd)

            lan_cmd = stack._find_nabdh_cmd(lan=True, port=8777)
            self.assertIsNotNone(lan_cmd)
            self.assertIn("--lan", lan_cmd)
            self.assertNotIn("0.0.0.0", lan_cmd)
        finally:
            if old_env is None:
                os.environ.pop("HAYULA_NABDH_DIR", None)
            else:
                os.environ["HAYULA_NABDH_DIR"] = old_env
