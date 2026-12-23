# Migrar la integración de Android a Gradle Ivy

> [!IMPORTANT]
> **Android 3.5.4 se obtiene desde GitHub Releases mediante Gradle Ivy.** Si vienes de Maven Central, debes actualizar tanto la configuración del repositorio como la versión de la dependencia. El grupo y el nombre del módulo se mantienen.

Conserva los JWT, el contrato, la licencia de tu app y las personalizaciones.

## Si usabas Maven Central

1. Agrega el [repositorio exclusivo de BecomeDigital](INSTALACION.md#descarga-desde-github-releases) a `settings.gradle` o `settings.gradle.kts`. Mantén `mavenCentral()` y `google()` para las demás dependencias.
2. Cambia la versión de la dependencia a `ai.becomedigital:identity-verification:3.5.4`. Usa la misma coordenada en todas las variantes y conserva la plataforma de Compose y el desugaring.
3. Si utilizas un catálogo de versiones o bloqueos, actualiza la referencia y revisa los hashes y las versiones resueltas con la [guía de seguridad](SEGURIDAD_IVY.md).

## Si ya usabas una candidata con Ivy

Mantén el repositorio. Sustituye `3.5.4-rc.17` por `3.5.4` en la dependencia y, si corresponde, en `demoSdkVersion`. Actualiza el verificador para que admita versiones finales y revisa los seis hashes del AAR, el XML, el POM y sus firmas. Los nombres y los metadatos cambian aunque el AAR sea idéntico.

## Si usabas un AAR local

1. Retira la declaración `implementation files("libs/becomedigitalsdk.aar")` o la referencia equivalente que utiliza tu aplicación.
2. Retira la copia local de `becomedigitalsdk.aar` para que tampoco se incluya mediante una regla `fileTree`.
3. Si configuraste `flatDir` exclusivamente para este archivo, retíralo. Conserva los repositorios que necesiten otras dependencias de tu app.
4. Retira las declaraciones manuales que agregaste exclusivamente como dependencias de BecomeDigital. El descriptor Ivy ya las incluye. Conserva las que tu aplicación utiliza directamente y compáralas con la [referencia de dependencias compartidas](DEPENDENCIAS.md).
5. Conserva `app/src/main/assets/com.become.blinkid.key`, los permisos, los recursos de localización y la configuración de desugaring de tu aplicación.

## Agregar la dependencia publicada

Sigue la [guía de instalación](INSTALACION.md) para configurar los repositorios, la versión de la biblioteca, la plataforma de Compose y el desugaring de la app.

Continúa con la [inicialización y configuración pública](README.md#iniciar-una-verificación). Si además vienes de una versión con firma de credenciales, consulta por separado la [migración a JWT](AUTENTICACION.md).

## Verificar el resultado

Sincroniza el proyecto y comprueba la coordenada exacta resuelta. Compila las variantes de desarrollo y publicación, incluida la [configuración con R8](docs/R8.md) cuando corresponda. En un dispositivo físico ARM compatible, prueba la licencia, los permisos, la captura, la validación facial, la cancelación y los resultados antes de distribuir tu app.

## Volver a una versión disponible en Maven Central

Elige una versión existente en [Maven Central](https://central.sonatype.com/artifact/ai.becomedigital/identity-verification). Retira el bloque exclusivo de Ivy y la aplicación del script `verify-ivy.gradle` para ese canal. Fija la versión elegida y usa sus bloqueos y hashes aprobados. Conserva la verificación estricta de Gradle.
