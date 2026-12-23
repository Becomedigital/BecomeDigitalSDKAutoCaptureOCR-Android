# Cambios de la SDK

## 3.5.4 — 2026-12-23

### Novedades

- La aplicación puede descargar la biblioteca desde GitHub Releases con Gradle Ivy y verificar la integridad y las firmas de los archivos.
- Se puede personalizar el indicador de progreso, el tamaño de los textos, los colores, los botones, el logo y las ilustraciones. Las guías de captura admiten instrucciones de audio.
- Los errores de envío y consulta incluyen una referencia de soporte cuando está disponible. El pie de pantalla muestra la versión instalada.

### Cambios

- La verificación respeta el orden configurado para el país y el tipo de documento. Cada selector se puede omitir cuando hay una sola opción válida y los datos están completos.
- La política de tratamiento de datos conserva el formato de los títulos, las listas y los enlaces. La bienvenida muestra las etapas configuradas.
- Al completar el registro se envía la información automáticamente y se conserva la consulta de resultados cuando está activada.

### Correcciones

- Al repetir una captura se descarta el aviso anterior. Los reintentos de holograma solicitan una foto nueva hasta alcanzar el límite configurado.
- La validación de la selfie distingue un rechazo de una interrupción del servicio. Se evita duplicar el envío al regresar a la pantalla de procesamiento.

## 3.5.4-rc.17 — 2026-12-23

### Novedades

- La descarga para pruebas incluye un manifiesto que permite comprobar la integridad de todos los archivos de instalación.
- La guía de integración explica cómo validar automáticamente la descarga y las dependencias antes de compilar la aplicación.

## 3.5.4-rc.16 — 2026-12-22

### Novedades

- Se pueden personalizar el indicador de progreso, su posición, el tamaño de los textos, el logo y las ilustraciones. Las guías de captura admiten instrucciones de audio.
- La aplicación puede indicar el país y el tipo de documento al iniciar la verificación. Se omite cada selector cuando hay una sola opción válida y los datos están completos.
- Los mensajes de error de envío y consulta incluyen una referencia de soporte disponible en error.supportCode cuando la aplicación recibe el error.
- El pie de pantalla muestra la versión instalada junto a Powered by Become Digital.
- Se admiten ilustraciones personalizadas en la guía de documento, la guía de selfie y la confirmación de salida.

### Cambios

- La selección del país y del documento respeta el orden configurado. Las guías opcionales se pueden omitir sin saltar los permisos ni la aceptación de la política de tratamiento de datos.
- Se amplían las opciones de personalización de textos, colores y botones.
- Si falla la validación del holograma, se pide una nueva foto en cada reintento hasta alcanzar el límite configurado.
- La política de tratamiento de datos conserva el formato de los títulos, las listas y los enlaces. Se ajustan los espacios de las pantallas según la configuración.
- Al completar el registro, la información se envía automáticamente. La aplicación recibe la respuesta sin pedir otra confirmación y conserva la consulta de resultados cuando está activada.
- Durante la validación del documento y la selfie, el envío y la consulta, el indicador y el mensaje se centran entre el logo y el pie de pantalla.
- La bienvenida presenta las etapas del flujo configurado y permite mostrar un aviso de privacidad independiente de la aceptación de la política de tratamiento de datos.
- Se ajustaron los textos y el orden de los botones en las pantallas de selección, captura, revisión y envío según la personalización de la aplicación.

### Correcciones

- Al quitar una personalización, la pantalla vuelve a usar la presentación predeterminada.
- En la reverificación se comprueba la identidad antes de abrir la cámara y se permite repetir la selfie si la comparación falla.
- Al repetir una captura se descarta el aviso anterior. La validación de la selfie diferencia un rechazo de una interrupción del servicio.
- Al volver a la pantalla de envío, la solicitud en curso continúa sin iniciarse de nuevo. Si se permite reintentar, la persona puede hacerlo desde el mensaje de error.
- Los logos horizontales conservan sus proporciones y los títulos de la bienvenida se muestran sin duplicaciones.

## 3.5.4-rc.2 — 2026-12-02

### Novedades

- Los errores que finalizan la verificación incluyen un código que la aplicación puede usar para decidir cómo responder. También se informa el código del servicio y el estado HTTP cuando están disponibles.

### Correcciones

- Los colores personalizados de ocho dígitos conservan el tono y la transparencia configurados para el contrato.

## 3.5.3 — 2026-11-27

### Cambios

- Se restablece el flujo anterior de inicio de la cámara durante la captura de documentos.

## 3.5.2 — 2026-11-26

### Novedades

- La revisión del documento permite abrir cada imagen en pantalla completa, ampliarla y desplazarse por ella.

### Cambios

- La captura conserva más detalle en las imágenes del documento durante la verificación.

### Correcciones

- La captura muestra un indicador mientras se prepara la cámara y permite reintentar si la preparación falla.

## 3.5.2-rc.1 — 2026-11-26

### Cambios

- Las imágenes completas del documento conservan las dimensiones de captura y se envían en JPEG de calidad máxima.
- La captura automática solicita mayor resolución en equipos compatibles.

## 3.5.1 — 2026-11-05

### Novedades

- Permite integrar la verificación de identidad mediante Maven Central con una versión exacta.

### Cambios

- Actualiza las ilustraciones de introducción de documento y rostro, conservando su transparencia y adaptación a los modos claro y oscuro.
- La revisión del documento muestra un lado a la vez y permite navegar entre las imágenes, conservando sus proporciones en pantallas de distintos tamaños.

### Correcciones

- Evita que las imágenes del documento desborden el espacio disponible durante la revisión.
- Solicita repetir la captura automática cuando falta la imagen necesaria para revisar el documento.
- Identifica la entrega como 3.5.1 en el diagnóstico de integración.

## 3.5.1-rc.3 — 2026-11-05

### Cambios

- Actualiza las ilustraciones de introducción de documento y rostro, conservando su transparencia y adaptación a los modos claro y oscuro.
- La revisión del documento muestra un lado a la vez y permite navegar entre las imágenes, conservando sus proporciones en pantallas de distintos tamaños.

### Correcciones

- Evita que las imágenes del documento desborden el espacio disponible durante la revisión.
- Solicita repetir la captura automática cuando falta la imagen necesaria para revisar el documento.

## 3.5.1-rc.2 — 2026-11-04

### Cambios

- Esta versión candidata conserva la API de integración, la configuración pública y los resultados de verificación de 3.5.1-rc.1.

## 3.5.1-rc.1 — 2026-11-04

### Correcciones

- El identificador de versión integrado corresponde a la entrega 3.5.1 para facilitar el diagnóstico de integración.

## JWT por operación — 29 de octubre de 2026

- Permite utilizar JWT diferentes para crear la verificación y consultar su resultado mediante `verificationResultsJwt`.
- Conserva las firmas anteriores y los resultados de las integraciones existentes.
- Actualiza el ejemplo y el diagnóstico de rechazos HTTP 403 en la consulta.

Consulta los [ejemplos de configuración y migración](AUTENTICACION.md).

## 1.3.0 — 29 de octubre de 2026

- Agrega la firma de inicialización con JWT obtenido por la integración.
- Conserva la firma anterior con credenciales, marcada como deprecada con indicaciones de migración.
- Mantiene los resultados, callbacks y parámetros opcionales de las integraciones existentes.
- Actualiza el demo para utilizar JWT como ejemplo recomendado.
- Conserva la captura automática de documentos con reconocimiento OCR y la alternativa manual.

Consulta los [ejemplos de ambas firmas y la guía de migración](AUTENTICACION.md).

## Validación facial — 27 de octubre de 2026

- Mejora la compatibilidad del envío de selfies para su validación.
- Respeta el límite de intentos automáticos de validación de la selfie.
- Amplía el diagnóstico opcional para identificar los motivos de repetición de la captura facial.
- Actualiza los textos predeterminados y la aplicación de las personalizaciones del contrato.

Después de reemplazar el archivo de la SDK, compila tu app con las dependencias de la [guía de instalación](INSTALACION.md) y comprueba la verificación completa en un dispositivo físico. La API de inicialización de esta entrega se describe en el [README](README.md).
