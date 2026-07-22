# Panel de control central CTMIA

Panel para comprobar estado del servidor y proyectos CTMIA. Internamente sigue
siendo el proyecto `test-center`, pero el nombre publico es Panel de control
central.

## Uso rapido

```bash
python3 app.py --host 127.0.0.1 --port 8100
```

Unidad systemd preparada:

```text
/etc/systemd/system/ctmia-test-center.service
```

Abrir:

```text
http://127.0.0.1:8100/
```

Ruta publica objetivo:

```text
https://ctmia.apponline.es/test-center/
```

La ruta publica requiere sesion `ctmia_session` emitida por el portal raiz
`https://ctmia.apponline.es/`. Si no hay sesion valida, el panel redirige a la
raiz con `?next=/test-center/`.

## API

- `GET /api/status`: ejecuta todos los checks.
- `GET /api/projects`: devuelve catalogo de proyectos/checks.
- `GET /api/check/<id>`: ejecuta solo un proyecto/check.

## Que comprueba

- Servidor: disco, memoria, carga, procesos clave, puertos y URLs locales.
- Proyectos: existencia de carpeta, estado Git, servicios systemd, puertos y endpoints HTTP configurados.

El panel no reinicia servicios ni modifica proyectos. Solo lee estado.
