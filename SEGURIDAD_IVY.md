# Verificación de candidatas Android en entornos empresariales

Usa esta guía junto con la [instalación por Ivy](INSTALACION.md#candidatas-con-descarga-desde-github-releases). La descarga es pública. No configures tokens en Gradle. Las credenciales de la aplicación y la licencia de captura se gestionan por separado.

## Establecer la confianza

1. Confirma con Become Digital por un segundo canal la huella PGP `17DAC92C9A0749A31848020319F71524B284C07B`. Si ya tienes una huella aprobada, conserva ese valor hasta que se confirme una rotación.
2. Obtén el [llavero público](Demo/AndroidBlinkIDIntegration/gradle/become-release.gpg) y el [verificador para Gradle](Demo/AndroidBlinkIDIntegration/gradle/verify-ivy.gradle). Revisa el código del verificador antes de incorporarlo. Guarda ambos archivos en el directorio `gradle/` de la aplicación. El SHA-256 del llavero es `5f94e486d8aee1bb2a492ab5d527744c6145712b80a0772395251941da8f1fb1`.
3. Instala GnuPG con `gpgv` en las máquinas de desarrollo y de compilación. Si el IDE no lo encuentra, indica la ruta absoluta en la propiedad local `gpgvExecutable`. La clave pública viaja con el proyecto y no se consulta ningún servidor de claves durante la verificación.
4. Elige una [candidata publicada](https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases) con el indicador **Immutable** y el archivo `SHA256SUMS.asc`. Conserva su versión exacta en la propiedad `demoSdkVersion`. Comprueba que se permiten las redirecciones HTTPS de los archivos de GitHub. No deshabilites la validación TLS.

## Validar en cada compilación

Usa el repositorio exclusivo y la plataforma de Compose de la guía de instalación. En el módulo de la aplicación con Gradle Groovy, utiliza la misma versión para la dependencia y para el verificador. El script se aplica después del complemento de Android.

```groovy
dependencies {
    implementation "ai.becomedigital:identity-verification:${providers.gradleProperty('demoSdkVersion').get()}"
}

apply from: rootProject.file('gradle/verify-ivy.gradle')

configurations.configureEach {
    if (name in ['debugCompileClasspath', 'debugRuntimeClasspath',
                 'releaseCompileClasspath', 'releaseRuntimeClasspath']) {
        resolutionStrategy.activateDependencyLocking()
    }
}
dependencyLocking { lockMode = LockMode.STRICT }
```

El paso `verifyBecomeIvy` exige firmas válidas del AAR, el descriptor y el POM antes de `preBuild`. Los archivos de firma no forman parte del APK. Incluye en el bloqueo las configuraciones propias de cada variante adicional de tu aplicación.

## Aprobar los hashes y las versiones

Descarga el manifiesto y su firma de la misma versión. Desde la raíz del proyecto valida el manifiesto con el llavero aprobado y compara los valores SHA-256 con los archivos descargados.

```sh
gpgv --keyring "$PWD/gradle/become-release.gpg" SHA256SUMS.asc SHA256SUMS
```

Conserva en `gradle/verification-metadata.xml` los hashes aprobados de la versión exacta, incluido el XML de Ivy, con `verify-metadata` activado. Revisa también los archivos de firma y el resto de las dependencias. Para el alta inicial o un cambio controlado de versión, genera la propuesta de hashes y bloqueos en un entorno aislado de revisión.

```sh
./gradlew --write-verification-metadata sha256 --write-locks :app:verifyBecomeIvy :app:assembleDebug :app:assembleRelease
```

Compara la propuesta con el manifiesto firmado y las fuentes aprobadas para terceros. Guarda los metadatos y los archivos de bloqueo revisados junto al proyecto. En compilaciones habituales usa verificación estricta, sin regenerar archivos. Configura también `distributionSha256Sum` para la versión exacta del Wrapper y verifica el JAR con los [checksums oficiales de Gradle](https://gradle.org/release-checksums/).

```sh
./gradlew --dependency-verification strict :app:verifyBecomeIvy :app:assembleRelease
```

## Responder a fallas

Si falta una firma, cambia el hash, aparece una clave desconocida o difiere una versión bloqueada, detén la entrega. Conserva la versión, el nombre del archivo y el diagnóstico sin credenciales. Confirma la huella y los archivos con soporte. No aceptes automáticamente un hash distinto ni elimines los controles para reintentar.

Para errores de conectividad, verifica la etiqueta exacta, el acceso a GitHub y las redirecciones del repositorio desde la red corporativa. En una red aislada, usa un espejo aprobado que conserve los mismos archivos y firmas. Si vuelves a Maven Central, cambia el repositorio, usa una versión disponible en ese canal y revisa sus metadatos y bloqueos por separado.
