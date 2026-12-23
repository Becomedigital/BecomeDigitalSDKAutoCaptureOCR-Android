# Demo de integración para Android

Este ejemplo integra BecomeDigital con la firma recomendada con JWT e ilustra cómo iniciar la verificación y recibir sus resultados desde una actividad de ejemplo.

## Usar la distribución publicada

Para ejecutar el ejemplo con **3.5.4**, actualiza la configuración de Maven Central incluida en el proyecto.

1. Sustituye el bloque `dependencyResolutionManagement` de `settings.gradle` por el [ejemplo de Gradle Ivy en Groovy](../../INSTALACION.md#descarga-desde-github-releases). Conserva `pluginManagement` y los demás ajustes.
2. En `app/build.gradle`, reemplaza la dependencia de BecomeDigital por `implementation "ai.becomedigital:identity-verification:3.5.4"`. Conserva la plataforma de Compose y el desugaring.
3. Para validar las firmas al compilar, sigue la [guía de verificación](../../SEGURIDAD_IVY.md). El llavero público y el script están en `gradle/`.

## Preparar el demo

1. Abre este directorio en Android Studio. Usa JDK 21 para Gradle y Android SDK 36.
2. En `app/build.gradle`, usa el identificador de aplicación autorizado para la licencia de tu app.
3. Copia `credentials.properties.example` como `credentials.properties`. Completa `jwt` con el token de creación (`verification:create`), `verificationResultsJwt` con el de consulta (`verification:get`) y `contractId`.
4. Agrega la licencia de tu app como `app/src/main/assets/com.become.blinkid.key`.
5. Compila y ejecuta la app en un dispositivo físico con Android 7.0 o posterior. Ingresa un ID de usuario y toca **Iniciar verificación**.

Ambos JWT deben estar vigentes, corresponder a producción y autorizar la operación correspondiente para tu contrato. Introduce solo sus valores, sin el prefijo `Bearer `. Los archivos de configuración y licencia son locales y sus valores no se incluyen en esta distribución.

## Usar el ejemplo en tu aplicación

El archivo `credentials.properties` permite introducir los dos JWT únicamente para esta prueba local. Los valores quedan incorporados a la app compilada; no publiques una app con un token de prueba. En tu integración real, obtén el JWT desde tu backend antes de iniciar la SDK y renueva los tokens vencidos. El demo no solicita ni renueva tokens.

Si falta la configuración o la licencia, el demo muestra un mensaje y no inicia la verificación. `BecomeSdkLauncher.kt` crea `BDIVConfig`, conserva los objetos necesarios y maneja los callbacks. La configuración local de diagnóstico sirve para revisar tus pruebas; desactívala al terminar.

La firma con credenciales sigue disponible y deprecada. Los ejemplos de ambas firmas y los pasos de migración están en la [guía de autenticación](../../AUTENTICACION.md).

Consulta también la [instalación](../../INSTALACION.md), [localización](../../docs/PERSONALIZACION_TEXTOS.md), [diagnóstico](../../docs/LOGGING.md) y [manejo de errores](../../docs/ERRORES.md).
