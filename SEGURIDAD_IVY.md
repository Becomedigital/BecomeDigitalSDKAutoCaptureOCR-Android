# Verificación de versiones de Android en entornos empresariales

Usa esta guía junto con la [instalación por Ivy](INSTALACION.md#descarga-desde-github-releases). La descarga es pública. No configures tokens en Gradle. Las credenciales de la aplicación y la licencia de captura se gestionan por separado.

## Establecer la confianza

1. Confirma con Become Digital por un segundo canal la huella PGP `17DAC92C9A0749A31848020319F71524B284C07B`. Si ya tienes una huella aprobada, conserva ese valor hasta que se confirme una rotación.
2. Obtén el [llavero público](Demo/AndroidBlinkIDIntegration/gradle/become-release.gpg) y el [verificador para Gradle](Demo/AndroidBlinkIDIntegration/gradle/verify-ivy.gradle). Revisa el código del verificador antes de incorporarlo. Guarda ambos archivos en el directorio `gradle/` de la aplicación. El SHA-256 del llavero es `5f94e486d8aee1bb2a492ab5d527744c6145712b80a0772395251941da8f1fb1`.
3. Instala GnuPG con `gpgv` en las máquinas de desarrollo y de compilación. Si el IDE no lo encuentra, indica la ruta absoluta en la propiedad local `gpgvExecutable`. La clave pública viaja con el proyecto y no se consulta ningún servidor de claves durante la verificación.
4. Elige una [versión publicada](https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases/tag/3.5.4) con el indicador **Immutable** y el archivo `SHA256SUMS.asc`. Conserva su versión exacta en la propiedad `demoSdkVersion`. Comprueba que se permiten las redirecciones HTTPS de los archivos de GitHub. No deshabilites la validación TLS.

En el archivo `gradle.properties` de la raíz, fija la versión que vas a validar.

```properties
demoSdkVersion=3.5.4
```

## Validar en cada compilación

Usa el repositorio exclusivo y la plataforma de Compose de la guía de instalación. En el módulo de la aplicación con Gradle Groovy, utiliza la misma versión para la dependencia y para el verificador. El script se aplica después del complemento de Android. Reemplaza la declaración de la dependencia del paso 2 por la siguiente y conserva la plataforma de Compose y el desugaring.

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

En `app/build.gradle.kts`, la misma configuración se expresa así.

```kotlin
dependencies {
    implementation("ai.becomedigital:identity-verification:" + providers.gradleProperty("demoSdkVersion").get())
}

apply(from = rootProject.file("gradle/verify-ivy.gradle"))

configurations.configureEach {
    if (name in setOf("debugCompileClasspath", "debugRuntimeClasspath",
                      "releaseCompileClasspath", "releaseRuntimeClasspath")) {
        resolutionStrategy.activateDependencyLocking()
    }
}
dependencyLocking { lockMode.set(LockMode.STRICT) }
```

El paso `verifyBecomeIvy` exige firmas válidas del AAR, el descriptor y el POM antes de `preBuild`. Los archivos de firma no forman parte del APK. Incluye en el bloqueo las configuraciones propias de cada variante adicional de tu aplicación.

## Aprobar los hashes y las versiones

Descarga [SHA256SUMS](https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases/download/3.5.4/SHA256SUMS) y [SHA256SUMS.asc](https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases/download/3.5.4/SHA256SUMS.asc) de la misma versión. Desde la raíz del proyecto valida el manifiesto con el llavero aprobado y compara los valores SHA-256 con los archivos descargados.

```sh
gpgv --keyring "$PWD/gradle/become-release.gpg" SHA256SUMS.asc SHA256SUMS
```

Los seis archivos de la versión 3.5.4 tienen los siguientes valores. Comprueba también el manifiesto con la clave aprobada antes de confiar en ellos.

| Archivo | SHA-256 |
| --- | --- |
| `identity-verification-3.5.4.aar` | `5286db54c6c2238e4b851467ac118535aa0d2409de2b7fc273ae74aa7818e688` |
| `identity-verification-3.5.4.aar.asc` | `1023de7d45e74dee250176f8fe311f630eb6b201778c9176ff93df92175bb162` |
| `identity-verification-3.5.4.pom` | `87d53a0ad5f9437424ee4773c92d3da1b24687afe590b92e049394e732114ad8` |
| `identity-verification-3.5.4.pom.asc` | `7490aa6407cc0d945c634ce9841ff56427a4c64a6d8a724b6d2a4f613506437e` |
| `ivy-3.5.4.xml` | `1d898671c9e9a177bc321da57dd7c089838a1e20f57f7a9ab995a568652b97db` |
| `ivy-3.5.4.xml.asc` | `3f11b4d1ca1ca9135077f4a6656e3268d2d0579a989dfed0caa7640200081d3c` |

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

Para errores de conectividad, verifica la etiqueta exacta, el acceso a GitHub y las redirecciones del repositorio desde la red corporativa. En una red aislada, usa un espejo aprobado que conserve los mismos archivos y firmas. Para regresar a una versión anterior publicada en Maven Central, sigue la [guía de migración](MIGRACION.md).
