"""Compara versiones y configuraciones transitivas de los dos consumidores de prueba."""
import difflib
from pathlib import Path
import sys


def graph(path):
    lines = [row.strip() for row in Path(path).read_text().splitlines() if row and not row.startswith(("#", "empty="))]
    # Las pruebas usan versiones distintas del mismo binario local para aislar las cachés.
    own = [row for row in lines if row.startswith("ai.becomedigital:identity-verification:")]
    if len(own) != 1 or set(own[0].split("=")[1].split(",")) != {"releaseCompileClasspath", "releaseRuntimeClasspath"}:
        raise ValueError("Se requiere la biblioteca en compilación y ejecución.")
    if not any(row.startswith("com.microblink:blinkid-core:") for row in lines):
        raise ValueError("No se resolvieron las dependencias nativas.")
    return sorted(set(lines) - set(own))


if __name__ == "__main__":
    left, right = map(graph, sys.argv[1:])
    if left != right:
        raise SystemExit("\n".join(difflib.unified_diff(left, right, "Maven", "Ivy", lineterm="")))
    baseline = graph(Path(__file__).resolve().parents[1] / "consumer.lockfile")
    if left != baseline:
        raise SystemExit("\n".join(difflib.unified_diff(baseline, left, "Aprobado", "Resuelto", lineterm="")))
    print("Mismas versiones y configuraciones en Maven e Ivy.")
