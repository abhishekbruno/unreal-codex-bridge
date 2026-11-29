import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_install import installer

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

spec = importlib.util.spec_from_file_location("doctor", SCRIPTS_DIR / "doctor.py")
doctor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(doctor)


class WorkflowTests(unittest.TestCase):
    def test_array_table_preserved(self):
        source = '[mcp_servers.unreal-mcp]\nurl = "old"\n[[other]]\nurl = "keep"\n'
        result = installer.update_toml_section(
            source, "mcp_servers.unreal-mcp", {"url": '"new"', "enabled": "true"}
        )
        self.assertIn('[[other]]\nurl = "keep"', result)
        self.assertLess(result.index("enabled = true"), result.index("[[other]]"))

    def test_empty_table_has_newline(self):
        result = installer.update_toml_section("[server]", "server", {"enabled": "true"})
        self.assertEqual(result, "[server]\nenabled = true\n")

    def test_backslash_replacement_safe(self):
        source = '[mcp_servers.unreal-mcp]\npath = "C:\\\\old"\n'
        result = installer.update_toml_section(
            source, "mcp_servers.unreal-mcp", {"path": r'"D:\Users\zone\Unreal"'}
        )
        self.assertIn(r'path = "D:\Users\zone\Unreal"', result)

    def test_doctor_offline_blocked_and_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as root:
            root_path = Path(root)
            project = root_path / "Game.uproject"
            project.write_text("{}", encoding="utf-8")
            engine = root_path / "UE_5.8"
            evidence = root_path / "evidence" / "doctor.json"
            argv = [
                "doctor",
                "--project",
                str(project),
                "--engine",
                str(engine),
                "--output",
                str(evidence),
            ]
            with (
                patch.object(sys, "argv", argv),
                patch.object(doctor.shutil, "which", return_value=None),
                patch.object(doctor.socket, "create_connection", side_effect=OSError("offline")),
            ):
                self.assertNotEqual(doctor.main(), 0)
            self.assertTrue(evidence.is_file())


if __name__ == "__main__":
    unittest.main()
