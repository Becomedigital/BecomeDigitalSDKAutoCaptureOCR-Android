#!/usr/bin/env python3
"""Prepara una aplicación consumidora de Maven o Ivy en un repositorio temporal."""

import importlib.util
import json
import os
from pathlib import Path
import re
import shutil


ROOT = Path(__file__).resolve().parents[2]


def prepare(root=ROOT):
    config = json.loads((root / '.github/distribution.json').read_text())
    spec = importlib.util.spec_from_file_location('maven', root / 'scripts/prepare_maven_release.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Este repositorio es efímero y no se firma ni se envía a un registro externo.
    value = (root / 'VERSION').read_text().strip() if (root / 'VERSION').exists() else '1.2.3'
    base = value
    ivy = os.environ.get("ANDROID_CI_CHANNEL") == "ivy"
    if ivy:
        reviewed = json.loads((root / ".github/release.json").read_text())["version"]
        if reviewed.split("-rc.")[0] != value:
            raise ValueError("La versión revisada no coincide con la biblioteca.")
        value = reviewed
    repository = root / 'dist/maven-repository'
    # En una final, los dos consumidores deben comparar exactamente el mismo AAR y POM.
    folder = repository / Path(*module.GROUP.split(".")) / module.ARTIFACT / value
    if ivy and value == base and folder.is_dir():
        if (folder / f"{module.ARTIFACT}-{value}.aar").read_bytes() != module.SDK.read_bytes():
            raise ValueError("El AAR temporal de Maven difiere de la entrega.")
    else:
        folder = module.stage(value, 'Prueba local de integración', 'https://example.invalid/ci-only', False, None)
    channel = "ivy" if ivy else "maven"
    if ivy:
        repository = root / 'dist/ivy'
        module.stage_ivy(folder, repository / value, value)
    target = Path(os.environ['RUNNER_TEMP']) / f'become-android-{channel}-ci'
    shutil.copytree(root / config['android_demo'], target, ignore=shutil.ignore_patterns(
        'build', '.gradle', '.kotlin', 'local.properties', 'credentials.properties'))
    build = target / 'app/build.gradle'
    text, count = re.subn(r'(?ms)^dependencies \{.*?^\}', '''dependencies {
    coreLibraryDesugaring 'com.android.tools:desugar_jdk_libs:2.1.5'
    implementation '%s:%s:%s'
}''' % (module.GROUP, module.ARTIFACT, value), build.read_text())
    if count != 1:
        raise ValueError('Se requiere un único bloque de dependencias de la aplicación.')
    bom = f"implementation platform('androidx.compose:compose-bom:{module.COMPOSE_BOM}')"
    if bom not in (root / 'INSTALACION.md').read_text():
        raise ValueError("Falta la plataforma de Compose en las instrucciones de Ivy.")
    text = text.replace("dependencies {", "dependencies {\n    " + bom, 1)
    # Fijar la versión local sin modificar el bloqueo de las dependencias externas.
    lock = (root / ".github/consumer.lockfile").read_text()
    lock = re.sub(r"(?m)^ai\.becomedigital:identity-verification:[^=]+=",
                  f"{module.GROUP}:{module.ARTIFACT}:{value}=", lock)
    (target / "app/gradle.lockfile").write_text(lock)
    build.write_text(text + """
dependencyLocking { lockMode = LockMode.STRICT }
configurations.configureEach {
    if (name in ['releaseCompileClasspath', 'releaseRuntimeClasspath']) {
        resolutionStrategy.activateDependencyLocking()
    }
}
tasks.register('compareResolution') {
    doLast {
        def rows = [:].withDefault { new TreeSet() }
        ['releaseCompileClasspath', 'releaseRuntimeClasspath'].each { key ->
            configurations.getByName(key).incoming.resolutionResult.allComponents.each { component ->
                if (component.id instanceof org.gradle.api.artifacts.component.ModuleComponentIdentifier) {
                    rows[component.id.displayName].add(key)
                }
            }
        }
        file('resolved.txt').text = rows.collect { id, names -> id + '=' + names.join(',') }.sort().join('\\n')
    }
}
""")
    settings = target / 'settings.gradle'
    text = settings.read_text()
    anchor = 'repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories {'
    if text.count(anchor) != 1:
        raise ValueError('No se encontró la configuración de repositorios esperada.')
    if ivy:
        # Probar el fragmento de instalación que recibe la aplicación cliente.
        guide = (root / "INSTALACION.md").read_text().split("### Descarga desde GitHub Releases", 1)[1]
        block = guide.split("```groovy", 1)[1].split("```", 1)[0]
        url = f"https://github.com/{config['repository']}/releases/download"
        if block.count(url) != 1:
            raise ValueError("La guía no indica la URL de la distribución Ivy.")
        text = re.sub(r"(?m)^dependencyResolutionManagement .*?$", block.replace(url, repository.as_uri()), text)
    else:
        text = text.replace(anchor, anchor + ' maven { url = uri(' +
            json.dumps(repository.as_uri()) + '); content { includeGroup(' + json.dumps(module.GROUP) + ') } };')
    settings.write_text(text)
    with Path(os.environ['GITHUB_ENV']).open('a') as environment:
        environment.write('ANDROID_CI_PROJECT=' + str(target) + '\n')
    print(f'La aplicación consumirá la coordenada mediante {channel} y sus dependencias transitivas.')


if __name__ == '__main__':
    prepare()
