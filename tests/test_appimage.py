import hashlib
import io
import json
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AppImageTests(unittest.TestCase):
    def setUp(self):
        self.api = runpy.run_path(str(ROOT / "bin/eva-appimage-download"))
        self.globals = self.api["download_appimage"].__globals__
        self.payload = bytearray(64)
        self.payload[:6] = b"\x7fELF\x02\x01"
        self.payload[8:11] = b"AI\x02"
        self.payload[18:20] = b"\x3e\x00"
        self.payload = bytes(self.payload)

    def release(self, digest=None):
        return {
            "tag_name": "v2.5.0",
            "assets": [{
                "name": "Eva-2.5.0.AppImage",
                "browser_download_url": "https://github.com/AmanicX/eva/releases/download/v2.5.0/Eva-2.5.0.AppImage",
                "digest": digest or "sha256:" + hashlib.sha256(self.payload).hexdigest(),
            }],
        }

    def mock_requests(self, release, payload=None):
        def open_url(url):
            content = json.dumps(release).encode() if "api.github.com" in url else (
                self.payload if payload is None else payload
            )
            return io.BytesIO(content)
        self.globals["open_url"] = open_url

    def test_versioned_release_is_verified_and_installed_atomically(self):
        self.mock_requests(self.release())
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "Eva.AppImage"
            self.api["download_appimage"](destination)
            self.assertEqual(destination.read_bytes(), self.payload)
            self.assertTrue(destination.stat().st_mode & 0o100)
            self.assertEqual([p.name for p in Path(directory).iterdir()], ["Eva.AppImage"])

    def test_bad_digest_leaves_no_final_or_temporary_file(self):
        self.mock_requests(self.release("sha256:" + "0" * 64))
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                self.api["download_appimage"](Path(directory) / "Eva.AppImage")
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_corrupt_payload_is_not_marked_executable(self):
        payload = b"not an AppImage"
        self.mock_requests(self.release("sha256:" + hashlib.sha256(payload).hexdigest()), payload)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                self.api["download_appimage"](Path(directory) / "Eva.AppImage")
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_existing_file_is_never_overwritten(self):
        self.mock_requests(self.release())
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "Eva.AppImage"
            destination.write_text("existing")
            with self.assertRaises(FileExistsError):
                self.api["download_appimage"](destination)
            self.assertEqual(destination.read_text(), "existing")

    def test_foreign_download_origin_is_rejected(self):
        release = self.release()
        release["assets"][0]["browser_download_url"] = "https://example.com/Eva.AppImage"
        self.mock_requests(release)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                self.api["download_appimage"](Path(directory) / "Eva.AppImage")

    def test_interrupted_download_removes_partial_files(self):
        class Interrupted(io.BytesIO):
            def read(self, size=-1):
                raise OSError("connection interrupted")

        release = self.release()
        self.globals["open_url"] = lambda url: (
            io.BytesIO(json.dumps(release).encode()) if "api.github.com" in url else Interrupted()
        )
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(OSError):
                self.api["download_appimage"](Path(directory) / "Eva.AppImage")
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_missing_digest_refuses_download(self):
        release = self.release()
        del release["assets"][0]["digest"]
        self.mock_requests(release)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                self.api["download_appimage"](Path(directory) / "Eva.AppImage")
            self.assertEqual(list(Path(directory).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
