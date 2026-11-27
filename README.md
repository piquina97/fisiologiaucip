# Curso de Fisiología en UCIP · sitio web

Sitio estático del Curso de Fisiología en UCIP (canal de YouTube @CursodefisiologiaenUCIP).
Coordinación: Pablo Vásquez Hoyos.

## Estructura

- `sitio/` es lo que se publica. Cloudflare Pages despliega esta carpeta en cada push a `main`.
  - `index.html`: la página completa (diseño, simuladores y lógica).
  - `sessions.json`: sesiones del curso y reuniones, generado desde el canal.
  - `casos.json`: casos originales de los talleres, sin datos de pacientes.
  - `invitados.json`: afiliación de invitados y docentes (con historial por fecha).
  - `lecturas.json`: lectura clave por sesión. Clave: id del video o fecha (AAAA-MM-DD). Valor: lista de `{ref, url, por}`.
  - `gases.json`: gases reales anonimizados para el lector de gases.
  - `analitica.json`: resumen de la analítica exportada de YouTube Studio.
  - `banner.jpg`, `logo.png`, `logo64.png`.
- `herramientas/`: `extract.js` (se pega en el navegador sobre la pestaña Videos del canal) y `process.py` (convierte la descarga en `sessions.json`).

## Datos que se editan a mano dentro de `index.html`

- `PROG`: programación del año en curso (fecha, módulo, tema, ponente).
- `PLAN`: temas propuestos para años futuros.
- `PROG_REU`: próximas reuniones mensuales anunciadas (INTERUCIP).
- `ZOOM_URL`, `HORA_INICIO`, `HORA_FIN`.

## Flujo semanal

1. Traer los videos nuevos del canal (extract.js + process.py) y actualizar `sitio/sessions.json`.
2. Leer en el Gmail de Pablo los mensajes con asunto que empiece por "Fisiología web:" y aplicar lo verificable:
   casos del taller (a `casos.json`), lecturas clave (a `lecturas.json`), invitaciones de reuniones (a `PROG_REU`),
   cambios de programación (a `PROG`), correcciones de nombres o afiliaciones (a `invitados.json` o al diccionario CANON de `process.py`).
3. Revisar que la página cargue sin errores a 1280 y 390 px.
4. Commit y push a `main`. Resumen corto a Pablo.

## Reglas

- Sin datos de pacientes ni nombres en los casos. Nombres de ponentes con nombre y dos apellidos, con tildes.
- No publicar correos personales. El único correo visible es el de sugerencias (pvasquezh@unal.edu.co).
- Español sobrio, sin rayas largas.
- Bogotá es habitual, no normal: el lector de gases usa valores normales fisiológicos.
