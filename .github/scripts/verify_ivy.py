"""Verifica los archivos firmados antes y después de la publicación pública de Ivy."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
KEYRING = ROOT / "Demo/AndroidBlinkIDIntegration/gradle/become-release.gpg"
FINGERPRINT = "17DAC92C9A0749A31848020319F71524B284C07B"
KEY_SHA256 = "5f94e486d8aee1bb2a492ab5d527744c6145712b80a0772395251941da8f1fb1"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signed_files(version):
    stem = f"identity-verification-{version}"
    return [f"{stem}.aar", f"{stem}.pom", f"ivy-{version}.xml", "SHA256SUMS"]


def verify_signature(path):
    check(sha(KEYRING) == KEY_SHA256, "El llavero de distribución cambió.")
    result = subprocess.run(["gpgv", "--keyring", str(KEYRING), "--status-fd", "1",
                             str(path) + ".asc", str(path)], capture_output=True, text=True)
    valid = any(line.startswith(f"[GNUPG:] VALIDSIG {FINGERPRINT} ")
                for line in result.stdout.splitlines())
    check(result.returncode == 0 and valid, f"Firma inválida para {path.name}.")


def verify_files(folder, version, approved):
    signed = signed_files(version)
    names = {name + suffix for name in signed for suffix in ("", ".asc")}
    names.update({"NOTAS.md", "artefactos.json", f"BecomeDigital-Android-{version}.zip"})
    check({p.name for p in folder.iterdir() if p.is_file()} == names, "Lista de archivos Ivy incorrecta.")
    for name in signed:
        verify_signature(folder / name)
    manifest = folder / "SHA256SUMS"
    expected = "".join(f"{sha(folder / name)}  {name}\n" for name in sorted(names)
                       if name not in {"SHA256SUMS", "SHA256SUMS.asc"})
    check(manifest.read_text() == expected, "SHA256SUMS no corresponde a los archivos.")
    check(approved["version"] == version and
          sha(folder / signed[0]) == approved["inputs"]["becomedigitalsdk.aar"],
          "El AAR no corresponde al commit aprobado.")
    check([sha(folder / f"BecomeDigital-Android-{version}.zip")] == approved["payload_sha256"],
          "El ZIP difiere de la entrega aprobada.")
    check(json.loads((folder / "artefactos.json").read_text()) ==
          {key: approved[key] for key in ("version", "inputs", "payload_sha256")},
          "Los metadatos difieren de los aprobados.")
    return names


def check_release(release, version, commit, names):
    check(release["tag_name"] == version and release["target_commitish"] == commit,
          "La versión o el commit publicado son incorrectos.")
    check(release.get("immutable") is True and release.get("prerelease") is ("-rc." in version)
          and release.get("draft") is False, "Canal incorrecto, borrador o publicación mutable.")
    check({asset["name"] for asset in release["assets"]} == names, "Archivos remotos inesperados.")


def verify_online(repo, version, folder, approved, names):
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    def api(path):
        return json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/{path}"]))
    release = api(f"releases/tags/{version}")
    check_release(release, version, commit, names)
    if "-rc." not in version:
        check(api("releases/latest")["id"] == release["id"], "La versión final no figura como la última estable.")
    ref = api(f"git/ref/tags/{version}")["object"]
    if ref["type"] == "tag":
        ref = api("git/tags/" + ref["sha"])["object"]
    check(ref["type"] == "commit" and ref["sha"] == commit, "El tag apunta a otro commit.")
    with tempfile.TemporaryDirectory() as temporary:
        dest = Path(temporary)
        for name in sorted(names):
            url = f"https://github.com/{repo}/releases/download/{version}/{name}"
            # Descarga anónima, sin el token de la API ni credenciales de usuario.
            subprocess.run(["curl", "-q", "--proto", "=https", "--proto-redir", "=https",
                            "-fsSL", "--retry", "2", "--max-time", "90", "-o", str(dest / name), url],
                           check=True)
            check(sha(dest / name) == sha(folder / name), f"Descarga diferente para {name}.")
        verify_files(dest, version, approved)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--online", action="store_true")
    args = parser.parse_args()
    version = os.environ["RELEASE_VERSION"]
    from distribution import version as validate_version
    validate_version(version)
    repo = json.loads((ROOT / ".github/distribution.json").read_text())["repository"]
    folder = Path(os.environ["RUNNER_TEMP"]) / "become-release"
    approved = json.loads((ROOT / ".github/release.json").read_text())
    names = verify_files(folder, version, approved)
    if args.online:
        for delay in (0, 5, 15, 30):
            time.sleep(delay)
            try:
                verify_online(repo, version, folder, approved, names)
                break
            except (subprocess.CalledProcessError, ValueError):
                if delay == 30:
                    raise
    print(f"{version} · SHA-256 y firmas verificadas. Archivos: {len(names)}.")


if __name__ == "__main__":
    main()
