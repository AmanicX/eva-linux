import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GrubPublicationTests(unittest.TestCase):
    def run_publication(self, mode):
        # Only temporary user-owned paths; no host sudo or GRUB commands run.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "grub.cfg").write_text("active boot configuration")
            (path / "defaults").write_text("new theme settings")
            (path / "defaults.backup").write_text("original settings")
            script = """
                source modules/09-grub.sh
                sudo() { "$@"; }
                step_error() { echo "$*" >&2; }
                grub-mkconfig() {
                    [[ "$MODE" != generate ]] || return 1
                    if [[ "$MODE" != empty ]]; then echo 'generated configuration' > "$2"; fi
                }
                grub-script-check() { [[ "$MODE" != syntax ]]; }
                mv() {
                    [[ "$MODE" != rename ]] || return 1
                    command mv "$@"
                }
                mktemp() {
                    [[ "$MODE" != temporary ]] || return 1
                    command mktemp "$@"
                }
                generate_and_publish_grub_config "$HOME/grub.cfg" "$HOME/defaults" "$HOME/defaults.backup"
            """
            result = subprocess.run(
                ["bash", "-c", script], cwd=ROOT,
                env={**os.environ, "HOME": directory, "MODE": mode},
                capture_output=True, text=True,
            )
            return (
                result, (path / "grub.cfg").read_text(), (path / "defaults").read_text(),
                list(path.glob("grub.cfg.eva.*")),
            )

    def test_failed_publication_keeps_boot_config_and_restores_defaults(self):
        for mode in ("rename", "empty", "syntax", "temporary", "generate"):
            with self.subTest(failure=mode):
                result, boot_config, defaults, staging = self.run_publication(mode)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(boot_config, "active boot configuration")
                self.assertEqual(defaults, "original settings")
                self.assertEqual(staging, [])

    def test_successful_publication_keeps_new_defaults(self):
        result, boot_config, defaults, staging = self.run_publication("success")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(boot_config, "generated configuration\n")
        self.assertEqual(defaults, "new theme settings")
        self.assertEqual(staging, [])


if __name__ == "__main__":
    unittest.main()
