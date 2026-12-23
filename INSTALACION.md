# Instalación para Android

> [!IMPORTANT]
> **Cambio de distribución en Android 3.5.4 · GitHub Releases y Gradle Ivy**
>
> La [versión 3.5.4](https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases/tag/3.5.4) se distribuye exclusivamente por GitHub Releases. Si tu proyecto solo consulta Maven Central para esta biblioteca, [agrega el repositorio Ivy](#descarga-desde-github-releases) antes de actualizar la dependencia. Conserva los demás repositorios para las otras bibliotecas.
>
> Si ya configuraste Ivy para una candidata, [actualiza la versión y las verificaciones de integridad](MIGRACION.md#si-ya-usabas-una-candidata-con-ivy).

Gradle descarga automáticamente el AAR y usa el descriptor XML para resolver las dependencias transitivas. No necesitas una cuenta de GitHub, un token de descarga ni copiar el AAR.

## Requisitos

| Requisito | Valor de referencia |
| --- | --- |
| Versión de BecomeDigital | [3.5.4](https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases/tag/3.5.4) |
| Coordenada Gradle | `ai.becomedigital:identity-verification:3.5.4` |
| Android mínimo | 7.0, API 24 |
| Arquitecturas admitidas | ARMv7 (`armeabi-v7a`) y ARM64 (`arm64-v8a`) |
| `compileSdk` / `targetSdk` de referencia | 36 / 36 |
| Android Gradle Plugin | 9.0.1 |
| Gradle | 9.2.1 |
| JDK para esta configuración | 21 |
| Compatibilidad de Java y Kotlin | 11 |
| Kotlin | 2.2.10 |

Selecciona JDK 21 para Gradle en Android Studio al usar esta configuración. La compatibilidad con Java 11 se refiere al código de la aplicación.

## 1. Configurar los repositorios

### Descarga desde GitHub Releases

Incorpora `exclusiveContent` en `dependencyResolutionManagement.repositories` de la raíz del proyecto. Conserva los demás repositorios que requiera tu app y evita duplicar el bloque si ya existe. El [filtro exclusivo de Gradle](https://docs.gradle.org/current/userguide/filtering_repository_content.html) reserva únicamente `ai.becomedigital:identity-verification` para Ivy. Las demás bibliotecas se resuelven mediante los repositorios habituales.

En **Groovy** usa `settings.gradle`.

```groovy
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
        exclusiveContent {
            forRepository {
                ivy {
                    url = uri("https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases/download")
                    patternLayout {
                        ivy "[revision]/ivy-[revision].xml"
                        artifact "[revision]/[artifact]-[revision](-[classifier]).[ext]"
                    }
                    metadataSources { ivyDescriptor() }
                }
            }
            filter { includeModule("ai.becomedigital", "identity-verification") }
        }
    }
}
```

En **Kotlin DSL** usa `settings.gradle.kts`.

```kotlin
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
        exclusiveContent {
            forRepository {
                ivy {
                    url = uri("https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases/download")
                    patternLayout {
                        ivy("[revision]/ivy-[revision].xml")
                        artifact("[revision]/[artifact]-[revision](-[classifier]).[ext]")
                    }
                    metadataSources { ivyDescriptor() }
                }
            }
            filter { includeModule("ai.becomedigital", "identity-verification") }
        }
    }
}
```

La ruta usa la versión exacta. Para 3.5.4, Gradle consulta [ivy-3.5.4.xml](https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases/download/3.5.4/ivy-3.5.4.xml) y descarga [identity-verification-3.5.4.aar](https://github.com/Becomedigital/BecomeDigitalSDKAutoCaptureOCR-Android/releases/download/3.5.4/identity-verification-3.5.4.aar). Evita el sufijo `@aar` porque omite los metadatos transitivos. Para evaluar una candidata que incluya el descriptor, sustituye el número de versión por la etiqueta completa de esa publicación.

Conserva la plataforma de Compose del paso 2. El descriptor Ivy especifica las bibliotecas y sus versiones, pero la gestión de versiones del POM se configura por separado. Consulta la [verificación de firmas y dependencias](SEGURIDAD_IVY.md) para proteger la descarga antes de compilar.

## 2. Agregar BecomeDigital al módulo de la app

En `app/build.gradle` con Groovy:

```groovy
android {
    compileSdk 36
    defaultConfig {
        minSdk 24
        targetSdk 36
    }
    compileOptions {
        coreLibraryDesugaringEnabled true
        sourceCompatibility JavaVersion.VERSION_11
        targetCompatibility JavaVersion.VERSION_11
    }
    kotlinOptions { jvmTarget = "11" }
}

dependencies {
    implementation platform('androidx.compose:compose-bom:2026.06.00')
    implementation "ai.becomedigital:identity-verification:3.5.4"
    coreLibraryDesugaring "com.android.tools:desugar_jdk_libs:2.1.5"
}
```

El equivalente en `app/build.gradle.kts` con Kotlin DSL:

```kotlin
android {
    compileSdk = 36
    defaultConfig {
        minSdk = 24
        targetSdk = 36
    }
    compileOptions {
        isCoreLibraryDesugaringEnabled = true
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    kotlinOptions { jvmTarget = "11" }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2026.06.00"))
    implementation("ai.becomedigital:identity-verification:3.5.4")
    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.1.5")
}
```

Incorpora estos bloques a la configuración existente de tu módulo. Conserva su `namespace`, su `applicationId` y los plugins que utiliza tu aplicación. El `applicationId` debe coincidir con el autorizado para tu licencia.

La biblioteca se integra con una sola coordenada de BecomeDigital. Gradle usa el descriptor Ivy para resolver sus dependencias transitivas. `coreLibraryDesugaring` es una configuración de compilación de la app necesaria para utilizar las API de Java requeridas en las versiones de Android admitidas; configúrala además de la dependencia de BecomeDigital.

Usa la versión exacta indicada, sin rangos ni versiones dinámicas. Conserva las dependencias que tu aplicación utiliza directamente. Antes de alinearlas o actualizarlas, compara las versiones declaradas, las resueltas y el alcance de compatibilidad en la [guía de dependencias compartidas](DEPENDENCIAS.md).

Con Android Gradle Plugin 9.0.1 y el plugin Kotlin de esta configuración, conserva estas opciones de `gradle.properties`:

```properties
android.useAndroidX=true
android.enableJetifier=true
android.builtInKotlin=false
android.newDsl=false
```

Si vienes de la integración por archivo, sigue la [migración a Gradle Ivy](MIGRACION.md) para retirar las referencias locales anteriores.

## 3. Agregar la licencia de la app

Solicita a BecomeDigital la licencia emitida para el `applicationId` de tu app y agrégala como **`app/src/main/assets/com.become.blinkid.key`**. Una variante con otro identificador requiere su propia licencia. No compartas el contenido de la licencia en registros ni documentación.

Los permisos de uso de esta versión se describen en las [condiciones de uso](README.md#condiciones-de-uso). El acceso y consumo de los servicios requieren el contrato y las credenciales correspondientes.

## 4. Configurar permisos

La integración requiere los permisos de Internet y cámara:

```xml
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.CAMERA" />
```

La SDK incluye estas declaraciones. Solicita el permiso de cámara en tiempo de ejecución antes de iniciar un flujo que lo requiera. Conserva las declaraciones que la SDK incorpora al manifiesto de tu app. Si tu contrato utiliza ubicación, revisa también los permisos correspondientes.

## 5. Comprobar la integración

1. Sincroniza el proyecto en Android Studio y confirma que Gradle resuelva `ai.becomedigital:identity-verification` con la versión exacta que configuraste.
2. Sigue el [ejemplo de inicialización](README.md#iniciar-una-verificación) con los JWT y el contrato de tu integración.
3. Compila las variantes de desarrollo y publicación de tu app. Si utilizas optimización, sigue la [configuración de R8](docs/R8.md).
4. En un dispositivo físico compatible, revisa permisos, captura documental, validación facial, cancelación y resultados. Usa también la variante de publicación de tu app.

Comprueba la resolución desde la raíz del proyecto. El informe debe mostrar `ai.becomedigital:identity-verification:3.5.4` y la variante de publicación debe compilar.

```sh
./gradlew :app:dependencyInsight --configuration releaseRuntimeClasspath --dependency ai.becomedigital:identity-verification
./gradlew :app:assembleDebug :app:assembleRelease
```

Consulta la [localización](docs/PERSONALIZACION_TEXTOS.md), el [manejo de errores](docs/ERRORES.md) y el [demo de integración](Demo/AndroidBlinkIDIntegration/README.md) para continuar.

## Arquitecturas y emuladores

Esta distribución admite ARMv7 y ARM64. No ofrece soporte de captura documental para `x86_64`. Para revisar la integración en un emulador, utiliza una arquitectura ARM compatible; las pruebas funcionales de cámara, documento y rostro se realizan en un dispositivo físico con una licencia válida para la app.

## Resolver problemas de instalación

| Situación | Qué revisar |
| --- | --- |
| Gradle no encuentra el paquete | Comprueba el bloque Ivy del paso 1, la etiqueta exacta y el acceso HTTPS a GitHub Releases y sus redirecciones. Para 3.5.4 se requiere Ivy aunque ya tengas Maven Central. |
| Falta una biblioteca transitiva | Conserva `google()`, `mavenCentral()`, la plataforma de Compose y `ivyDescriptor()`. Retira `@aar`. |
| Falla una firma o un hash | Detén la integración y revisa la [guía de seguridad](SEGURIDAD_IVY.md). |
| Clases duplicadas | Retira el AAR local y sus referencias anteriores siguiendo la [guía de migración](MIGRACION.md). |
| Se requiere desugaring | Habilita `coreLibraryDesugaringEnabled` y agrega la configuración indicada para el módulo de la app. |
| La verificación no acepta la licencia | Comprueba el nombre del archivo y el `applicationId` autorizado. |
| Falla la variante con optimización | Conserva las reglas de compatibilidad incluidas y revisa la [guía de R8](docs/R8.md). |
