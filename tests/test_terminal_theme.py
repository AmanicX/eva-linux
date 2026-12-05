import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "configs/noctalia/plugins/apex/customization/terminal_theme.py"
spec = importlib.util.spec_from_file_location("terminal_theme", SOURCE)
theme = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme)


class TerminalThemeTests(unittest.TestCase):
    def test_list_apply_and_reject_untrusted_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            themes = home / "themes"
            themes.mkdir()
            installed = themes / "sample.omp.json"
            installed.write_text("{}")
            (themes / "shiny.omp.yaml").write_text("version: 3\n")
            (themes / "not-theme.json").write_text("{}")
            config = home / ".config/ohmyposh/current.omp.json"
            (home / ".zshrc").write_text("# ohmyposh/current.omp.json\n")
            with patch.object(theme, "THEMES", themes), patch.object(theme, "CONFIG", config), \
                 patch.object(theme.Path, "home", return_value=home):
                self.assertEqual([r["name"] for r in theme.rows()], ["sample", "shiny"])
                theme.apply("sample")
                self.assertEqual(config.resolve(), installed)
                self.assertEqual(theme.rows()[0]["subtitle"], "Current theme")
                theme.apply("shiny")
                self.assertEqual(config.resolve(), themes / "shiny.omp.yaml")
                for name in ("../elsewhere", "sample/../../elsewhere", "missing"):
                    with self.subTest(name=name), self.assertRaises(ValueError):
                        theme.apply(name)
                self.assertEqual(config.resolve(), themes / "shiny.omp.yaml")

    def test_preserves_user_config_and_requires_opt_in_zshrc(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            themes = home / "themes"
            themes.mkdir()
            (themes / "sample.omp.json").write_text("{}")
            config = home / ".config/ohmyposh/current.omp.json"
            config.parent.mkdir(parents=True)
            config.write_text('{"custom": true}')
            (home / ".zshrc").write_text("# ohmyposh/current.omp.json\n")
            with patch.object(theme, "THEMES", themes), patch.object(theme, "CONFIG", config), \
                 patch.object(theme.Path, "home", return_value=home):
                with self.assertRaises(ValueError):
                    theme.apply("sample")
                self.assertEqual(config.read_text(), '{"custom": true}')
                config.unlink()
                (home / ".zshrc").write_text("my own prompt\n")
                with self.assertRaises(ValueError):
                    theme.apply("sample")
