"""La descarga debe fallar si falta la protección o si cambian los archivos."""
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

SPEC = importlib.util.spec_from_file_location("verify_ivy", Path(__file__).resolve().parents[1] / "scripts/verify_ivy.py")
v = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(v)


class IvyIntegrity(unittest.TestCase):
    def test_requires_immutable_and_complete_prerelease(self):
        data = dict(tag_name="3.5.4-rc.17", target_commitish="approved", immutable=True,
                    prerelease=True, draft=False, assets=[dict(name="abc")])
        v.check_release(data, "3.5.4-rc.17", "approved", {"abc"})
        for key, value in dict(tag_name="other", target_commitish="other", immutable=False,
                               prerelease=False, draft=True, assets=[]).items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                v.check_release({**data, key: value}, "3.5.4-rc.17", "approved", {"abc"})

    def test_invalid_signature_is_fatal(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.aar"
            path.write_bytes(b"test")
            path.with_suffix(".aar.asc").write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "Firma"):
                v.verify_signature(path)

    def test_keyring_is_pinned(self):
        self.assertEqual(v.sha(v.KEYRING), v.KEY_SHA256)
        with patch.object(v, "KEY_SHA256", "bad"), self.assertRaisesRegex(ValueError, "llavero"):
            v.verify_signature(Path("test"))

    def test_rejects_missing_assets(self):
        with TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, "Lista"):
            v.verify_files(Path(tmp), "3.5.4-rc.17", {})

    def test_rejects_changed_dependency_or_manifest(self):
        with TemporaryDirectory() as tmp, patch.object(v, "verify_signature"):
            root = Path(tmp)
            version = "3.5.4-rc.17"
            names = {name + ext for name in v.signed_files(version) for ext in ("", ".asc")}
            names.update({"NOTAS.md", "artefactos.json", f"BecomeDigital-Android-{version}.zip"})
            for name in names:
                (root / name).write_text("test")
            for name in ("identity-verification-3.5.4-rc.17.aar", "ivy-3.5.4-rc.17.xml"):
                (root / "SHA256SUMS").write_text("".join(
                    f"{v.sha(root / item)}  {item}\n" for item in sorted(names) if not item.startswith("SHA256SUMS")))
                (root / name).write_text("changed")
                with self.assertRaisesRegex(ValueError, "SHA256SUMS"):
                    v.verify_files(root, version, {})
