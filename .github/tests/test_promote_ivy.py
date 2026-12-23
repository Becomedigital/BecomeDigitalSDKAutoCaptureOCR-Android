"""La promoción conserva el AAR y la firma probados en la candidata."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import promote_ivy as promotion
import verify_ivy
import distribution as dist


class IvyPromotion(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.config = {"platform": "android", "repository": "owner/repo"}
        self.version = "3.5.4"
        self.candidate = "3.5.4-rc.17"
        module = dist.platform_module(self.config)
        name = module.ARTIFACT + "-" + self.version
        folder = self.out / "maven"
        folder.mkdir()
        self.aar = folder / (name + ".aar")
        self.aar.write_bytes(b"approved")
        (folder / (name + ".pom")).write_bytes(module.make_pom(self.version, "Prueba", "https://example.invalid"))
        self.record = dict(candidate=self.candidate, inputs={"becomedigitalsdk.aar": verify_ivy.sha(self.aar)})
        self.release = dict(tag_name=self.candidate, immutable=True, assets=[
            dict(name=module.ARTIFACT + "-" + self.candidate + ".aar.asc",
                 id=42, digest="sha256:" + dist.digest(b"original"))])
        patches = [
            patch.dict("os.environ", GITHUB_REF="refs/heads/main", CANDIDATE_BRANCH=""),
            patch.object(dist, "release_record", return_value=(self.record, "")),
            patch.object(dist, "gh_json", return_value=self.release),
            patch.object(promotion.subprocess, "check_output", return_value=b"original"),
            patch.object(verify_ivy, "verify_signature"),
        ]
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def stage(self):
        promotion.stage(self.config, self.version, self.out)

    def test_promotes_only_reviewed_binary_and_reuses_signature(self):
        self.stage()
        dist.release_record.assert_called_once_with(self.config, self.version)
        aar, pom, xml, sums = [self.out / name for name in verify_ivy.signed_files(self.version)]
        verify_ivy.verify_signature.assert_called_once_with(aar)
        self.assertEqual(aar.read_bytes(), b"approved")
        self.assertEqual(Path(str(aar) + ".asc").read_bytes(), b"original")
        self.assertEqual(ET.parse(xml).find("info").get("status"), "release")
        with patch.object(dist, "sign_files") as sign, patch.object(dist, "central_request") as central:
            promotion.sign_metadata(self.config, self.version, self.out)
            self.assertEqual([c.args[0] for c in sign.call_args_list], [[pom, xml], [sums]])
            central.assert_not_called()

    def test_requires_main_and_no_candidate_branch(self):
        for ref, branch in [("refs/tags/3.5.4", ""), ("refs/heads/main", "release/3.5.4")]:
            with patch.dict("os.environ", GITHUB_REF=ref, CANDIDATE_BRANCH=branch), self.assertRaises(dist.Invalid):
                self.stage()

    def test_rejects_non_final(self):
        with self.assertRaises(dist.Invalid):
            promotion.require_final(self.config, self.candidate)

    def test_requires_immutable_candidate(self):
        self.release["immutable"] = False
        with self.assertRaisesRegex(dist.Invalid, "inmutable"):
            self.stage()

    def test_rejects_different_aar(self):
        self.aar.write_bytes(b"other")
        with self.assertRaisesRegex(dist.Invalid, "AAR"):
            self.stage()

    def test_rejects_missing_or_different_signature(self):
        self.release["assets"][0]["digest"] = "sha256:invalid"
        with self.assertRaisesRegex(dist.Invalid, "firma"):
            self.stage()
        self.release["assets"].clear()
        with self.assertRaisesRegex(dist.Invalid, "firma"):
            self.stage()

    def test_requires_stable_release(self):
        release = dict(tag_name=self.version, target_commitish="approved", immutable=True,
                       prerelease=False, draft=False, assets=[dict(name="abc")])
        verify_ivy.check_release(release, self.version, "approved", {"abc"})
        with self.assertRaises(ValueError):
            verify_ivy.check_release({**release, "prerelease": True}, self.version, "approved", {"abc"})


class IvyConsumer(unittest.TestCase):
    def test_stable_smoke_uses_same_maven_package_without_overwrite(self):
        import json
        import shutil
        import smoke_android
        with TemporaryDirectory() as tmp, patch.dict("os.environ", RUNNER_TEMP=tmp, GITHUB_ENV=tmp + "/paths"):
            root = Path(tmp)
            config = dist.load(dist.ROOT / ".github/distribution.json")
            demo = config["android_demo"]
            for name in (".github/distribution.json", ".github/consumer.lockfile",
                         "scripts/prepare_maven_release.py", "INSTALACION.md",
                         demo + "/settings.gradle", demo + "/app/build.gradle"):
                (root / name).parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(dist.ROOT / name, root / name)
            (root / "becomedigitalsdk.aar").write_bytes(b"same AAR")
            (root / "VERSION").write_text("3.5.4")
            (root / ".github/release.json").write_text(json.dumps({"version": "3.5.4"}))
            for channel in ("maven", "ivy"):
                with patch.dict("os.environ", ANDROID_CI_CHANNEL=channel):
                    smoke_android.prepare(root)
            source = next((root / "dist/maven-repository").rglob("*.aar"))
            promoted = root / "dist/ivy/3.5.4" / source.name
            self.assertEqual(source.read_bytes(), promoted.read_bytes())
            self.assertEqual(source.with_suffix(".pom").read_bytes(), promoted.with_suffix(".pom").read_bytes())
            source.write_bytes(b"changed")
            with patch.dict("os.environ", ANDROID_CI_CHANNEL="ivy"), self.assertRaisesRegex(ValueError, "AAR temporal"):
                smoke_android.prepare(root)
