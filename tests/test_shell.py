import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ShellConfigTests(unittest.TestCase):
    def test_shipped_shell_parses_and_theme_is_json(self):
        result = subprocess.run(
            ["zsh", "-n", str(ROOT / "configs/zsh/zshrc")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        json.loads((ROOT / "configs/ohmyposh/1_shell.omp.json").read_text())

    def test_installer_preserves_existing_zshrc_and_installs_theme(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            (home / ".zshrc").write_text("# my own configuration\n")
            script = """
                set -Eeuo pipefail
                source modules/06-desktop-config.sh
                step_info() { :; }
                step_success() { :; }
                install_shell_config
            """
            result = subprocess.run(
                ["bash", "-c", script], cwd=ROOT, env={"HOME": directory, "PATH": "/usr/bin:/bin"},
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((home / ".zshrc").read_text(), "# my own configuration\n")
            self.assertTrue((home / ".config/ohmyposh/1_shell.omp.json").is_file())

    def test_installer_sets_up_new_zshrc(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                ["bash", "-c", "set -Eeuo pipefail; source modules/06-desktop-config.sh; step_info() { :; }; step_success() { :; }; install_shell_config"],
                cwd=ROOT, env={"HOME": directory, "PATH": "/usr/bin:/bin"},
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("oh-my-posh init zsh", (Path(directory) / ".zshrc").read_text())

    def test_current_palette_is_shipped_with_portable_settings(self):
        settings = (ROOT / "configs/noctalia/settings.toml").read_text()
        self.assertIn('community_palette = "Oasis Abyss"', settings)
        self.assertIn('source = "community"', settings)
        self.assertNotIn("/home/apex", settings)
        palette = json.loads((ROOT / "configs/noctalia/community-palettes/Oasis%20Abyss.json").read_text())
        self.assertEqual(palette["version"], 2)
        self.assertEqual(palette["dark"]["primary"], "#D06666")

    def test_package_manager_deploys_into_normal_profile(self):
        import tomllib
        with tempfile.TemporaryDirectory() as directory:
            env = {"HOME": directory, "PATH": "/usr/bin:/bin"}
            script = ROOT / "bin/eva-noctalia-package-manager-install"
            result = subprocess.run(["bash", str(script)], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            config = tomllib.loads((Path(directory) / ".config/noctalia/config.toml").read_text())
            self.assertEqual(config["plugins"]["enabled"], [
                "apex/package-manager", "apex/greeter", "apex/winexe"
            ])
            self.assertTrue(config["shell"]["polkit_agent"])
            self.assertEqual(config["shell"]["panel"]["transparency_mode"], "solid")
            self.assertTrue(config["plugin_settings"]["apex/package-manager"]["enable_changes"])
            plugin = Path(directory) / ".local/share/noctalia/plugins/apex/package-manager"
            self.assertTrue((plugin / "backend.py").is_file())
            self.assertTrue((plugin / "installer_window.py").is_file())
            self.assertTrue((plugin / "packager.luau").is_file())
            manifest = (plugin / "plugin.toml").read_text()
            self.assertIn('prefix = "packager"', manifest)
            self.assertNotIn('prefix = "install"', manifest)
            self.assertNotIn('prefix = "remove"', manifest)
            self.assertFalse((plugin / "confirm.luau").exists())
            self.assertTrue((plugin.parent / "greeter/greeter.luau").is_file())
            self.assertTrue((plugin.parent / "winexe/portal_chooser.py").is_file())
            portal = Path(directory) / ".config/xdg-desktop-portal/niri-portals.conf"
            self.assertIn("FileChooser=luciole;gtk;", portal.read_text())
            again = subprocess.run(["bash", str(script)], env=env, capture_output=True, text=True)
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertIn("updated", again.stdout)

    def test_existing_managed_registry_gains_plugins_without_losing_settings(self):
        import tomllib
        with tempfile.TemporaryDirectory() as directory:
            env = {"HOME": directory, "PATH": "/usr/bin:/bin"}
            script = ROOT / "bin/eva-noctalia-package-manager-install"
            path = Path(directory) / ".config/noctalia/config.toml"
            self.assertEqual(subprocess.run(["bash", str(script)], env=env).returncode, 0)
            original = path.read_text().replace(
                'enabled = ["apex/package-manager", "apex/greeter", "apex/winexe"]',
                'enabled = ["apex/package-manager"]',
            )
            path.write_text(original + '\n[extra]\ncustom = "preserved"\n')
            result = subprocess.run(["bash", str(script)], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            config = tomllib.loads(path.read_text())
            self.assertEqual(config["plugins"]["enabled"], [
                "apex/package-manager", "apex/greeter", "apex/winexe"
            ])
            self.assertEqual(config["extra"]["custom"], "preserved")

    def test_current_wallpaper_is_bundled(self):
        settings = (ROOT / "configs/noctalia/settings.toml").read_text()
        self.assertIn("wallpaperflare.com_wallpaper(22).jpg", settings)
        self.assertTrue((ROOT / "assets/wallpapers/wallpaperflare.com_wallpaper(22).jpg").is_file())


if __name__ == "__main__":
    unittest.main()
