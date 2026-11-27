"""Validate shared TCP tuning with a fake sysctl and isolated config files."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
MTU = "net.ipv4.tcp_mtu_probing"
RECEIVE = "net.ipv4.tcp_rmem"
SEND = "net.ipv4.tcp_wmem"
BEFORE = {
    MTU: "0", RECEIVE: "4096 131072 6291456", SEND: "4096 16384 4194304",
    "net.ipv4.tcp_congestion_control": "bbr", "net.core.default_qdisc": "fq",
}
SYSCTL = r'''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
flag, argument = sys.argv[1:]
path = Path(os.environ["TCP_FIXTURE_STATE"])
state = json.loads(path.read_text())
if flag == "-n":
    print(state[argument])
elif flag == "-w":
    key, value = argument.split("=", 1)
    state[key] = value
    path.write_text(json.dumps(state))
    if key == os.environ.get("TCP_FIXTURE_FAIL_KEY") and value.endswith("8388608"):
        sys.exit(1)
else:
    sys.exit(1)
'''


@unittest.skipUnless(os.name == "posix" and all(shutil.which(x) for x in ("bash", "jq")), "Linux tools required")
class TcpTuningTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory(prefix="box-tcp-test-")
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.sysctl_dir = self.root / "etc/sysctl.d"
        self.sysctl_dir.mkdir(parents=True)
        self.config = self.sysctl_dir / "99-box-panels-tcp.conf"
        self.state = self.root / "runtime.json"
        self.state.write_text(json.dumps(BEFORE))
        fake = self.root / "sysctl"
        fake.write_text(SYSCTL)
        fake.chmod(0o700)
        self.env = dict(os.environ, PATH=f"{self.root}:{os.environ['PATH']}", TCP_FIXTURE_STATE=str(self.state))

    def panel(self, action, cap="0", source="xray-manager.sh", confirmation="return 0", **env):
        return subprocess.run(
            ["bash", "-c", r'''source "$1"
prompt() { printf -v "$1" '%s' "$TCP_FIXTURE_CAP"; }
''' + f"confirm() {{ {confirmation}; }}\n" +
             'configure_tcp_tuning "$2" "$3"', "test", str(REPO / source), str(self.root), action],
            env=dict(self.env, TCP_FIXTURE_CAP=cap, **env), capture_output=True, text=True, timeout=20,
        )

    def runtime(self):
        return json.loads(self.state.read_text())

    def test_preset_applied_in_xray_restores_from_sing_box(self):
        result = self.panel("apply", "8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("4096 131072 6291456 → 4096 131072 8388608", result.stdout)
        expected = dict(BEFORE)
        expected.update({MTU: "1", RECEIVE: "4096 131072 8388608", SEND: "4096 16384 8388608"})
        self.assertEqual(self.runtime(), expected)
        self.assertIn(f"{MTU} = 1", self.config.read_text())
        self.assertEqual(self.config.stat().st_mode & 0o777, 0o600)
        self.assertNotEqual(self.panel("apply", "16", source="sing-box-manager.sh").returncode, 0)
        result = self.panel("restore", source="sing-box-manager.sh")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.runtime(), BEFORE)
        self.assertFalse(self.config.exists())

    def test_decline_and_conflicting_persistent_settings_make_no_writes(self):
        cancelled = self.panel("apply", confirmation="return 1")
        self.assertEqual(cancelled.returncode, 0, cancelled.stderr)
        other = self.sysctl_dir / "zz-external.conf"
        other.write_text(f"{MTU} = 0\n")
        self.assertNotEqual(self.panel("apply").returncode, 0)
        self.assertEqual(other.read_text(), f"{MTU} = 0\n")
        self.assertEqual(self.runtime(), BEFORE)
        self.assertFalse(self.config.exists())

    def test_write_failure_rolls_back_even_if_failed_write_had_effect(self):
        result = self.panel("apply", "8", TCP_FIXTURE_FAIL_KEY=SEND)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(SEND, result.stderr)
        self.assertEqual(self.runtime(), BEFORE)
        self.assertFalse(self.config.exists())

    def test_restore_preserves_external_runtime_and_configuration(self):
        result = self.panel("apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.runtime(), dict(BEFORE, **{MTU: "1"}))
        profile = self.config.read_bytes()
        external = dict(BEFORE, **{MTU: "2"})
        self.state.write_text(json.dumps(external))
        self.assertNotEqual(self.panel("restore").returncode, 0)
        self.assertEqual(self.runtime(), external)
        self.assertEqual(self.config.read_bytes(), profile)


if __name__ == "__main__":
    unittest.main()
