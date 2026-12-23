"""Promueve por Ivy el AAR y la firma de la candidata aprobada."""
import argparse
import os
from pathlib import Path
import subprocess

import distribution as dist
import verify_ivy as integrity


def require_final(config, version):
    dist.require(config["platform"] == "android" and dist.version(version)[3] == 1,
                 "Se requiere una versión final de Android.")
    dist.require(os.getenv("GITHUB_REF") == "refs/heads/main" and not os.getenv("CANDIDATE_BRANCH"),
                 "La versión final requiere la entrega revisada en main.")


def stage(config, version, output):
    require_final(config, version)
    # release_record exige la confirmación funcional, la misma base y los mismos
    # hashes del AAR, los archivos de integración y el paquete de la candidata.
    record, _ = dist.release_record(config, version)
    candidate = record["candidate"]
    repo = config["repository"]
    release = dist.gh_json(f"repos/{repo}/releases/tags/{candidate}")
    dist.require(release.get("immutable") is True and release.get("tag_name") == candidate,
                 "Se requiere una candidata inmutable.")
    module = dist.platform_module(config)
    poms = list((output / "maven").rglob("*.pom"))
    dist.require(len(poms) == 1, "Se requiere un único POM.")
    aar, _, _ = module.stage_ivy(poms[0].parent, output, version)
    dist.require(integrity.sha(aar) == record["inputs"]["becomedigitalsdk.aar"],
                 "El AAR no coincide con la candidata validada.")
    signature = f"{module.ARTIFACT}-{candidate}.aar.asc"
    assets = [asset for asset in release["assets"] if asset["name"] == signature]
    dist.require(len(assets) == 1, "Falta la firma del AAR aprobado.")
    data = subprocess.check_output(["gh", "api", f"repos/{repo}/releases/assets/{assets[0]['id']}",
                                    "-H", "Accept: application/octet-stream"])
    dist.require(assets[0].get("digest") == "sha256:" + dist.digest(data),
                 "La firma descargada difiere de la publicación aprobada.")
    Path(str(aar) + ".asc").write_bytes(data)
    integrity.verify_signature(aar)


def sign_metadata(config, version, output):
    require_final(config, version)
    aar, pom, descriptor, manifest = [output / name for name in integrity.signed_files(version)]
    integrity.verify_signature(aar)
    dist.sign_files([pom, descriptor])
    dist.write_checksums(output)
    dist.sign_files([manifest])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["stage", "sign"])
    operation = stage if parser.parse_args().action == "stage" else sign_metadata
    operation(dist.load(dist.ROOT / ".github/distribution.json"), os.environ["RELEASE_VERSION"],
              Path(os.environ["RUNNER_TEMP"]) / "become-release")
