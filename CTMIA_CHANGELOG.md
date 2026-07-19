# CTMIA_CHANGELOG

## 2026-07-19 07:53:00 UTC
- Se actualiza el catalogo del Test Center: `PDF Content Toolkit` pasa a mostrarse como `Utilidades PDF`, se separa `CTMIA Auth` como proyecto propio y se anaden descripciones y accesos DEV/PROD/local por proyecto.
- Se consolida en Git el detalle de disco por bloques: proyectos con carpetas/BBDD, sistema con archivos grandes y papelera.
- Version DEV preparada: `0.1.2`.

## 2026-07-15 14:05:00 UTC
- Gustavo aviso que el panel mostraba error en PDF Vectorizer porque buscaba `pdf-vectorizer-app`, carpeta que ya no existe localmente.
- Se corrige el Test Center para usar `pdf-content-toolkit`, mostrar el nombre actual PDF Content Toolkit, incluir URLs/puertos DEV/PROD y ocultar proyectos `deprecated` por defecto salvo `CTMIA_INCLUDE_DEPRECATED=1`.
