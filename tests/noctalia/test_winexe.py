"""No executable is run in these tests; Wine integration requires manual confirmation."""

import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch


BACKEND_PATH = (
    Path(__file__).resolve().parents[2]
    / "configs/noctalia/plugins/apex/winexe/backend.py"
)
spec = importlib.util.spec_from_file_location("winexe_backend", BACKEND_PATH)
backend = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backend)


class WinexeTests(unittest.TestCase):
    def test_detect_existing_user_local_wine(self):
        wine = backend.detect_wine()
        # An installed runner is selected even when /usr/bin/wine is missing.
        if Path.home().joinpath(".local/opt/wine-11.23/usr/bin/wine").exists():
            self.assertEqual(wine, str(Path.home() / ".local/opt/wine-11.23/usr/bin/wine"))

    def test_name_and_exe_validation(self):
        self.assertEqual(backend.suggested_name("/tmp/My_App-v2.exe"), "My App v2")
        with tempfile.TemporaryDirectory() as tmp:
            invalid = Path(tmp) / "fake.txt"
            invalid.write_bytes(b"data")
            with self.assertRaises(ValueError):
                backend.check_exe(invalid)

    def test_save_only_after_explicit_call_and_persistent_paths(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"XDG_DATA_HOME": tmp}):
            exe = Path(tmp) / 'Test "100%".exe'
            exe.write_bytes(b"MZ")
            wine = Path(tmp) / "usr/bin/wine"
            wine.parent.mkdir(parents=True)
            (Path(tmp) / "usr/lib/wine").mkdir(parents=True)
            (wine.parent / "wineserver").touch()
            wine.write_bytes(b"runner")
            prefix = Path(tmp) / "prefix"
            self.assertFalse(list((Path(tmp) / "applications").glob("*.desktop")) if (Path(tmp) / "applications").exists() else [])
            entry = backend.save(exe, wine, prefix, "My App")
            contents = entry.read_text()
            self.assertIn("Name=My App\n", contents)
            self.assertIn("--launch", contents)
            self.assertIn("X-Eva-Winexe=true", contents)
            self.assertNotIn(str(exe), contents)
            config = json.loads(next((Path(tmp) / "eva-winexe").glob("*.json")).read_text())
            self.assertEqual(config["exe"], str(exe))
            self.assertEqual(config["prefix"], str(prefix))
            self.assertEqual(config["wine"], str(wine))
            self.assertTrue((Path(tmp) / "eva-winexe/backend.py").exists())

    def test_invalid_name_never_creates_entry(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"XDG_DATA_HOME": tmp}):
            exe = Path(tmp) / "game.exe"
            wine = Path(tmp) / "usr/bin/wine"
            wine.parent.mkdir(parents=True)
            (Path(tmp) / "usr/lib/wine").mkdir(parents=True)
            (wine.parent / "wineserver").touch()
            exe.touch()
            wine.touch()
            with self.assertRaises(ValueError):
                backend.save(exe, wine, Path(tmp) / "prefix", "Bad\nName")
            self.assertFalse((Path(tmp) / "applications").exists())

    def test_launch_rejects_arbitrary_config_paths(self):
        with self.assertRaises(ValueError):
            backend.launch("../settings")

    def test_desktop_quoting_escapes_field_codes(self):
        self.assertEqual(backend.desktop_quote('/tmp/My "100%" $app'), '"/tmp/My \\"100%%\\" \\$app"')

    def test_test_run_uses_persisted_prefix_and_working_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "game.exe"
            exe.touch()
            wine = Path(tmp) / "usr/bin/wine"
            wine.parent.mkdir(parents=True)
            wine.touch()
            (Path(tmp) / "usr/lib/wine").mkdir(parents=True)
            (wine.parent / "wineserver").touch()
            prefix = Path(tmp) / "isolated"
            with patch.object(backend.subprocess, "Popen", return_value=Mock()) as popen:
                backend.start_exe(wine, prefix, exe)
            args, kwargs = popen.call_args
            self.assertEqual(args[0], [str(wine), str(exe)])
            self.assertEqual(kwargs["cwd"], str(exe.parent))
            self.assertEqual(kwargs["env"]["WINEPREFIX"], str(prefix))
            self.assertEqual(kwargs["env"]["WINEDLLPATH"], str(Path(tmp) / "usr/lib/wine"))


if __name__ == "__main__":
    unittest.main()
