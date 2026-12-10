"""Copia del canal (canal.json.gz) y paso de los datos del navegador al repositorio.

python3 -I canal.py ids                 imprime los ids conocidos como arreglo JSON (para window.__canal)
python3 -I canal.py importar ARCHIVO    lee el texto CANALGZ:...:FIN devuelto por window.__b64 (en cualquier archivo,
                                        p. ej. el resultado guardado de la herramienta), valida y actualiza canal.json.gz
python3 -I canal.py nuevas              compara sessions.json con la última versión en git y lista sesiones nuevas
"""
import base64, gzip, json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
CANAL = os.path.join(AQUI, 'canal.json.gz')


def leer():
    with gzip.open(CANAL, 'rt', encoding='utf-8') as f:
        return json.load(f)


def ids():
    print(json.dumps([v['id'] for v in leer()['videos']]))


def importar(ruta):
    txt = open(ruta, encoding='utf-8', errors='replace').read()
    m = re.search(r'CANALGZ:([A-Za-z0-9+/=\\n\s]+?):FIN', txt)
    if not m:
        sys.exit('No encontré el bloque CANALGZ:...:FIN en ' + ruta)
    b64 = re.sub(r'\\n|\s', '', m.group(1))
    nuevo = json.loads(gzip.decompress(base64.b64decode(b64)))
    viejo = leer() if os.path.exists(CANAL) else {'videos': [], 'playlists': {}}
    nv, vv = len(nuevo['videos']), len(viejo['videos'])
    sin_desc = sum(1 for v in nuevo['videos'] if not v['d'])
    print(f'videos: {vv} -> {nv}; listas: {len(nuevo["playlists"])}; sin descripción: {sin_desc}; fallidos: {nuevo.get("fallidos")}')
    # salvaguardas: no reemplazar la copia por una extracción incompleta
    if nv < vv - 3 or not nuevo['playlists'] or sin_desc > max(5, nv // 20):
        sys.exit('Extracción incompleta: no se actualiza canal.json.gz. Repetir window.__canal.')
    # un video que falló al leerse conserva sus datos anteriores
    previo = {v['id']: v for v in viejo['videos']}
    tengo = {v['id'] for v in nuevo['videos']}
    for i in nuevo.get('fallidos') or []:
        if i in previo and i not in tengo:
            nuevo['videos'].append(previo[i])
    nuevo['videos'].sort(key=lambda v: v.get('pd', ''), reverse=True)
    nuevo.pop('fallidos', None)
    with gzip.open(CANAL, 'wt', encoding='utf-8') as f:
        json.dump(nuevo, f, ensure_ascii=False)
    print('nuevos en el canal:', [(v['id'], v['pd'][:10], v['t']) for v in nuevo['videos'] if v['id'] not in previo])


def nuevas():
    antes = json.loads(subprocess.run(['git', 'show', 'HEAD:sessions.json'], cwd=AQUI, capture_output=True, text=True, check=True).stdout)
    ahora = json.load(open(os.path.join(AQUI, 'sessions.json'), encoding='utf-8'))
    k = {(s['date'], s['t']) for s in antes}
    for s in ahora:
        if (s['date'], s['t']) not in k:
            print(s['date'], '|', s['t'], '|', ', '.join(s['n']), '|', s['u'], '|', s['r'], '|', s['m'], '|', [v[0] for v in s['v']])


if __name__ == '__main__':
    accion = sys.argv[1] if len(sys.argv) > 1 else ''
    if accion == 'ids':
        ids()
    elif accion == 'importar' and len(sys.argv) > 2:
        importar(sys.argv[2])
    elif accion == 'nuevas':
        nuevas()
    else:
        sys.exit(__doc__)
