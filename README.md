# Curso de Fisiología en UCIP · sitio web

Sitio estático del Curso de Fisiología en UCIP (canal de YouTube @CursodefisiologiaenUCIP).
Coordinación: Pablo Vásquez Hoyos.

## Estructura

Todo está en la raíz del repositorio. Cloudflare Pages publica la raíz en cada push a `main`.

- `index.html`: la página completa (diseño, simuladores y lógica).
- `sessions.json`: sesiones del curso y reuniones, generado desde el canal.
- `casos.json`: casos originales de los talleres, sin datos de pacientes.
- `invitados.json`: afiliación de invitados y docentes (con historial por fecha).
- `lecturas.json`: lectura clave por sesión. Clave: id del video o fecha (AAAA-MM-DD). Valor: lista de `{ref, url, por}`.
- `gases.json`: gases reales anonimizados para el lector de gases.
- `analitica.json`: resumen de la analítica exportada de YouTube Studio.
- `banner.jpg` y `banner.webp` (computador, recorte del banner del canal), `banner-movil.jpg` y `banner-movil.webp` (celular), `logo.png`, `logo64.png`.
- `canal.json.gz`: copia completa de los datos del canal (videos, descripciones, listas). Fuente de `sessions.json`.
- Herramientas: `extract.js` (se pega en el navegador integrado sobre cualquier página de youtube.com), `canal.py` (recibe lo que devuelve el navegador y actualiza `canal.json.gz`) y `process.py` (convierte `canal.json.gz` en `sessions.json`).

## Datos que se editan a mano dentro de `index.html`

- `PROG`: programación del año en curso (fecha, módulo, tema, ponente).
- `PLAN`: temas propuestos para años futuros.
- `PROG_REU`: próximas reuniones mensuales anunciadas (INTERUCIP).
- `ZOOM_URL`, `HORA_INICIO`, `HORA_FIN`.

## Flujo semanal

1. Traer los videos del canal y actualizar `sessions.json`:
   - En el navegador integrado, abrir https://www.youtube.com/@CursodefisiologiaenUCIP/videos (no importa si el panel está oculto: no se lee la página, solo se hacen consultas).
   - Pegar `extract.js`; luego `window.__canal(IDS)` con IDS = salida de `python3 -I canal.py ids`.
   - Consultar `window.__estado` cada 20 a 30 s hasta `listo: true` (unos 2 minutos). Si `error` no está vacío, repetir.
   - Pedir `window.__b64`. El resultado es grande y la sesión lo guarda en un archivo; correr `python3 -I canal.py importar <ese archivo>`.
     No se usa la carpeta Descargas. canal.py no reemplaza la copia si la extracción viene incompleta.
   - `python3 -I process.py canal.json.gz` y `python3 -I canal.py nuevas` para listar las sesiones nuevas.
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
