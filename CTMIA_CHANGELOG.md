# CTMIA_CHANGELOG

## 2026-07-25 08:35:00 UTC
- Se anade contexto semanal por tarjeta desde `maintenance/context-monitor`.
- La tarjeta `Servidor VPS` muestra el resumen general semanal.
- Se anaden acciones para solicitar contexto al instante o enviar instrucciones al agente.
- Version DEV preparada: `0.1.8`.

## 2026-07-23 07:05:00 UTC
- En tarjetas de proyectos, los botones pasan al footer y quedan como `Probar` y `Petición IA`.
- `Petición IA` despliega un textarea inline para redactar la solicitud sin abrir prompt del navegador.
- Version DEV preparada: `0.1.6`.

## 2026-07-25 07:55:00 UTC
- Se muestran plegadas por defecto las tarjetas en estado OK.
- Las tarjetas con aviso o error quedan desplegadas para ver motivo, accion y reporte de incidencia.
- Version produccion preparada: `0.1.7`.

## 2026-07-22 06:03:00 UTC
- Se cambia el nombre publico de `CTMIA Test Center` a `Panel de control central CTMIA`, manteniendo `test-center` como identificador interno.
- Se actualiza la tarjeta propia del panel con descripcion orientada a catalogo central DEV/PROD, checks y versionado.
- Se anade acceso DEV registrado a `CTMIA Auth`.
- Se actualizan textos internos de servicio, despliegue e informes para usar el nuevo nombre publico.
- Version DEV preparada: `0.1.5`.

## 2026-07-21 16:18:00 UTC
- Se anade en cada tarjeta el boton `Pedir informe`: solicita que revisar, crea una peticion autorizada con el estado completo de la tarjeta y la lanza hacia el chat Telegram configurado.

## 2026-07-21 15:58:00 UTC
- Se fuerza `safe.directory` en cada ejecucion Git del Test Center para evitar `dubious ownership` aunque el servicio use otro usuario/HOME.

## 2026-07-21 15:45:00 UTC
- Se renombra `Tema` a `Proyecto` en las tarjetas, se muestran dependencias pulsables y el detalle filtra al proyecto actual junto con el proyecto del que depende.
- Se registran los repositorios del workspace como `safe.directory` para eliminar los avisos Git de `dubious ownership` en los checks.

## 2026-07-21 15:25:00 UTC
- Se muestra la ocupacion en disco por proyecto en la informacion de cada tarjeta y como fila de check dentro del detalle del proyecto.

## 2026-07-20 09:10:00 UTC
- Se cambia la cabecera del panel a "Acceso central a proyectos y herramientas" y se muestra la regla operativa de superusuario: si ya esta identificado, los proyectos integrados no deben pedir login de nuevo.
- Se hace visible BI importaciones, se separa QR Libre como proyecto propio y se anade Hoteles gobernanta como proyecto pendiente de runtime/repositorio.
- Se anaden enlaces GitHub explicitos en el acceso de proyecto, con CTM ERP, CTM Angular y PrestaShop ERP marcados como proyectos especiales de acceso directo al repositorio.
- Version DEV preparada: `0.1.4`.

## 2026-07-19 10:08:00 UTC
- Se completa el catalogo de proyectos: se anaden Mantenimiento hotel, OpenEdge Gateway, CTMIA Infra, Herramientas Python, Happy Tech Log y Skill Panel.
- Las tarjetas muestran version detectada desde `VERSION`, `package.json` o `pyproject.toml`, y enlace al repositorio Git cuando exista.
- Se amplian accesos DEV/PROD/local de Partes, miDNI/QR, OCR albaranes, Dashboard hotel, Mantenimiento hotel, OpenEdge Gateway, CTMIA Auth y Test Center.
- Version DEV preparada: `0.1.3`.

## 2026-07-19 07:53:00 UTC
- Se actualiza el catalogo del Test Center: `PDF Content Toolkit` pasa a mostrarse como `Utilidades PDF`, se separa `CTMIA Auth` como proyecto propio y se anaden descripciones y accesos DEV/PROD/local por proyecto.
- Se consolida en Git el detalle de disco por bloques: proyectos con carpetas/BBDD, sistema con archivos grandes y papelera.
- Version DEV preparada: `0.1.2`.

## 2026-07-15 14:05:00 UTC
- Gustavo aviso que el panel mostraba error en PDF Vectorizer porque buscaba `pdf-vectorizer-app`, carpeta que ya no existe localmente.
- Se corrige el Test Center para usar `pdf-content-toolkit`, mostrar el nombre actual PDF Content Toolkit, incluir URLs/puertos DEV/PROD y ocultar proyectos `deprecated` por defecto salvo `CTMIA_INCLUDE_DEPRECATED=1`.
