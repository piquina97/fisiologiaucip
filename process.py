import json, re, unicodedata, collections

import sys, os
_src = sys.argv[1] if len(sys.argv) > 1 else 'raw.json'
import gzip
_d = json.load(gzip.open(_src, 'rt', encoding='utf-8') if _src.endswith('.gz') else open(_src, encoding='utf-8'))
if isinstance(_d, dict) and 'videos' in _d:
    raw = _d['videos']; pl = {k: (v.split() if isinstance(v, str) else v) for k, v in _d['playlists'].items()}
else:
    raw = _d; pl = {k: v.split() for k, v in json.load(open('playlists.json')).items()}
# nombres normalizados guardados (para que se conserven entre actualizaciones)

def strip_acc(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

W = r"[A-ZÁÉÍÓÚÑ][a-záéíóúñü]+|[A-Z]\."
N = r"(?:%s)(?:\s+(?:de\s+la\s+|del\s+|de\s+)?(?:%s)){1,4}" % (W, W)
MARK = re.compile(r"(👨‍⚕️|👩‍⚕️|👨‍⚕|👩‍⚕|🎙️|🎙|🗣️|🗣|🎤)")
STOP = {'Res', 'Residente', 'Residentes', 'Cuidado', 'Curso', 'Universidad', 'Intensivista', 'Hoy', 'El', 'La',
        'En', 'Esta', 'Este', 'Fellow', 'Fellows', 'Pediatra', 'Programa', 'Intensivo', 'Pediátrico', 'Medicina',
        'Crítica', 'Jefe', 'Servicio', 'Estudiante', 'Médico', 'Conferencista', 'Expositora', 'Expositor', 'Dra', 'Dr',
        'Ponente', 'Con', 'Facilitadores', 'Posición', 'Invitados', 'Invitada', 'Invitado', 'Tema', 'Nuevo', 'Taller'}

pats = [
    re.compile(r"(?:Dr\(a\)\.|Dra?\.|[Dd]octora?|[Pp]rofesora?|Prof\.)\s+(" + N + ")"),
    re.compile(r"(?:A cargo de|a cargo de|Expositora?:|Ponente:|Conferencista:|Con:)\s*(?:Dra?\.\s*|[Dd]octora?\s+)?(" + N + ")"),
    re.compile(r"(?:Hoy|hoy|tarde de hoy|noche de hoy|día de hoy)[,]?\s+(?:el\s+|la\s+)?(" + N + r")\s*,?\s+(?:[Rr]esidente|fellow)"),
    re.compile(r"(?:presentación de|charla de|presentada por|por)\s+(" + N + r")\s*,\s*(?:[Rr]esidente|fellow)"),
    re.compile(r"(?:En este video( educativo)?,)\s*(" + N + r")\s*,\s*(?:[Rr]esidente|fellow)"),
]

def clean_name(n):
    toks = [t for t in n.split() if t.strip('.,') not in STOP]
    while toks and toks[-1] in ('de', 'la', 'del'):
        toks.pop()
    return ' '.join(toks)

def names_from(d):
    d = d.replace('*', '').replace('-ludwing', 'Ludwing')
    lines = [l.strip() for l in d.split('\n')]
    out = []
    for i, l in enumerate(lines):
        if MARK.search(l):
            rest = MARK.sub('', l).strip()
            rest = re.sub(r'^(Dra?\.|Expositora?:|Ponente:|Conferencista:|Invitad[oa]s?.*:)\s*', '', rest).strip()
            cand = rest if rest else (lines[i + 1] if i + 1 < len(lines) else '')
            cand = re.sub(r'^(Dra?\.)\s*', '', cand)
            m = re.match(N, cand)
            if m:
                c = clean_name(m.group(0))
                if len(c.split()) >= 2:
                    out.append(c)
            if out:
                break
    if not out:
        for p in pats:
            m = p.search(d)
            if m:
                c = clean_name(m.group(m.lastindex))
                if len(c.split()) >= 2:
                    out.append(c)
                    break
    # second presenter "X y Y"
    m = re.search(r"Dras?\.\s+(" + N + r")\s+y\s+(" + N + ")", d)
    if m:
        out = [clean_name(m.group(1)), clean_name(m.group(2))]
    return out

def uni(d):
    s = strip_acc(d).lower()
    for k, v in [('icesi', 'Universidad ICESI'), ('rosario', 'Universidad del Rosario'), ('sabana', 'Universidad de La Sabana'),
                 ('bosque', 'Universidad El Bosque'), (r'\bces\b', 'Universidad CES'),
                 ('nacional', 'Universidad Nacional de Colombia'), ('antioquia', 'Universidad de Antioquia')]:
        if re.search(k, s):
            return v
    return ''

def role(d):
    if re.search(r'residente|fellow', d, re.I):
        return 'Fellow'
    if re.search(r'intensivista|profesor|cardi[oó]log|neur[oó]log|especialista|invitad|paliativ|pediatra', d, re.I):
        return 'Profesor'
    return ''

MANUAL = {
    'eo7UoLxYD_Y': ['Andrés Felipe Núñez Arboleda'],  # 2026-12-15 INTERUCIP; los invitados van en invitados.json
    '3pKbRLgaG70': ['Cristian Ramírez Cruz'], 'aZiQh-gQK8U': ['Cristian Ramírez Cruz'],  # 2026-12-02, ponente según PROG
    'b-eVEMWAXaE': ['Lina María Nieto Cubides'],
    '7lCsjozOUK8': ['Lina María Nieto Cubides'],
    'v722kqAv2N8': ['Luis Fernando Carvajal Kalil'],  # id -> names (from descriptions read by hand)
    'OtkHh2Jrx5E': ['Eliana Carolina Reina Rodríguez'],
    '_vnO8sNYnTY': ['Angélica Rodríguez'], '8ooO6s5SasM': ['Orlando Mizar de la Hoz'],
    'eWydeWQ1Lzs': ['Ana María Bejarano'], '57sSiPIKezw': ['Orlando Mizar de la Hoz'],
    'JcHtleBUnkc': ['Catalina Corrales'], 'E74fqLxC86k': ['Alejandra Vega'], '0OaoweEBklo': ['Diana Escobar'],
    '5aKzkf--p1o': ['Angélica Rodríguez'], 'TIEMjQw6y7E': ['Shirley Lamprea'], '2o2fiH3C-jU': ['Shirley Lamprea'],
    'sgeyPe33QQM': ['Luis Ricardo González'], '393eWbJiHNk': ['Ricardo Hernández Sarmiento'],
    'Da3GEnKFdfk': ['Hulizay Paola Alzate Hernández', 'Lorena Alejandra Higuera Álvarez'],
    '5BP91T_X4O4': ['Luisa Fernanda Vélez'], '_CD5iH7n3iE': ['Briam Damián Beltrán Hernández'],
    'uyBRBaWfFXg': ['Briam Damián Beltrán Hernández'], 'Kg61PGb4y1Q': ['Ludwing Gallo Motta'],
    'MLI99_inHjg': ['Héctor Andrés Romero Castro'], 'NLwR4344mWY': ['María Juliana Silva Valencia'],
    '2sWMJwRYk4E': ['María Camila Sossa Alarcón'], 'kmqASYxA4To': ['John Alexander González Muñoz'],
    '1xz6jMbupog': ['Ludwing Gallo Motta'], 'RCanD-Sd9pA': ['Ludwing Gallo Motta'],
    'PG2lNq4I4GY': ['Ángela María Aristizábal Echeverry'], 'rTKFvXEPV0U': ['Nathalia Cuellar Zapata'],
    '2MxKiMQWYJY': ['Lucía Margarita Guzmán Soto'], 'imN1vTXLLFQ': ['Lina María Nieto'],
    'zEPmlbnPiZY': ['Natalia Chacón Hernández'], 'CeFDeHp_qBA': ['Lucía Margarita Guzmán Soto'],
}
MANUAL_UNI = {'3pKbRLgaG70': 'Universidad de La Sabana', 'aZiQh-gQK8U': 'Universidad de La Sabana', '57sSiPIKezw': 'Universidad Nacional de Colombia', 'hyiGKarVZRc': 'Universidad Nacional de Colombia', '5aKzkf--p1o': 'Universidad del Rosario', 'qMIHIC48JPs': 'Universidad Nacional de Colombia', 'DXHrsdRtGoI': 'Universidad Nacional de Colombia', 'rTKFvXEPV0U': 'Universidad del Rosario', '7Xb2nBT1yNE': 'Universidad del Rosario', '3wrQVYz_Jp0': 'Universidad ICESI', '9h5qod66-cQ': 'Universidad ICESI', 'FW_CezQERVY': 'Universidad ICESI', 'noKcYFia0dQ': 'Universidad ICESI', '5BP91T_X4O4': 'Universidad CES', '_CD5iH7n3iE': 'Universidad del Rosario', 'uyBRBaWfFXg': 'Universidad del Rosario',
              'sgeyPe33QQM': ''}

# canonical names
CANON = {
    'shiley lamprea': 'Shirley Vanessa Lamprea Pineda', 'shirley lamprea': 'Shirley Vanessa Lamprea Pineda',
    'shirley v lamprea': 'Shirley Vanessa Lamprea Pineda',
    'juan sebastian barjas': 'Juan Sebastián Barajas', 'juan sebastian bajaras': 'Juan Sebastián Barajas',
    'jenninfer guijarro tovar': 'Jennifer Guijarro Tovar', 'marcela puin turnay': 'Marcela Puin Tumay',
    'carolina cass cetain': 'Carolina Casas Certain', 'eliana alvarez galan': 'Eliana Álvarez Galván',
    'eliana alvarez': 'Eliana Álvarez Galván', 'luis fernanda velez': 'Luisa Fernanda Vélez',
    'luisa fernanda velez': 'Luisa Fernanda Vélez', 'steffanie flores': 'Steffanie Flórez Mercado',
    'bryam damian beltran hernandez': 'Briam Damián Beltrán Hernández',
    'juanita medina barragan': 'María Juanita Medina Barragán', 'juanita medina': 'María Juanita Medina Barragán',
    'maria juanita medina barragan': 'María Juanita Medina Barragán', 'juanita maria medina barragan': 'María Juanita Medina Barragán',
    'andrea pardo': 'Andrea Pardo', 'william cruz mussusi': 'William Cruz Mussusí',
    'daniel melo restrepo': 'Daniel Melo Restrepo', 'gerson rodriguez': 'Gerson Rodríguez',
    'mario martinez': 'Mario Andrés Martínez Solarte', 'catalina gutierrez reyes': 'Cindy Catalina Gutiérrez Reyes',
    'angela lince': 'Ángela María Lince González', 'angela maria lince gonzalez': 'Ángela María Lince González',
    'paula andrea moreno campino': 'Paola Andrea Romero Campiño', 'esteban estrada pedrozo': 'José Esteban Estrada Pedrozo',
    'delfin supelano gallego': 'Delfín Supelano Gallego', 'angelica rodriguez': 'María Angélica Rodríguez Suesca',
    'maria angelica rodriguez': 'María Angélica Rodríguez Suesca', 'diana escobar': 'Diana Paola Escobar Serna',
    'orlando mizar': 'Orlando Mizar de la Hoz', 'ana maria bejarano': 'Ana María Bejarano Quintero',
    'cesar llanos': 'César David Llanos Sanclemente', 'laura nino': 'Laura Fernanda Niño Jaimes',
    'laura alarcon': 'Laura Carolina Alarcón Forero', 'jairo castro': 'Jairo Castro Jerez',
    'kasey fuentes': 'Kasey Fuentes Bernal', 'jennifer morantes': 'Jennifer Morantes Flórez',
    'mauricio sarta': 'Carlos Mauricio Sarta Mantilla', 'ricardo hernandez': 'Ricardo Hernández Sarmiento',
    'maria paula salazar': 'María Paula Salazar González', 'paola alzate': 'Hulizay Paola Alzate Hernández',
    'paola alzate hernandez': 'Hulizay Paola Alzate Hernández', 'yinna villa': 'Yinna Villa Rosero',
    'lorena higuera': 'Lorena Alejandra Higuera Álvarez', 'mario reyes': 'Mario Andrés Reyes Tellez',
    'mario reyes tellez': 'Mario Andrés Reyes Tellez', 'marco fidel sierra': 'Marco Fidel Sierra Zúñiga',
    'jennifer guijarro': 'Jennifer Guijarro Tovar', 'douglas prieto': 'Douglas Enrique Prieto Alarcón',
    'juan david bustos sanchez': 'Juan David Bustos Sánchez', 'pamela torres': 'Pamela Torres González',
    'maria camila perez': 'María Camila Pérez', 'vanessa lasso': 'Vanessa Lasso García',
    'andres felipe rodriguez': 'Andrés Felipe Rodríguez Galeano', 'juan david suarez marrique': 'Juan David Suárez Manrique',
    'erika johana ruge joya': 'Erika Johanna Ruge Joya', 'hector romero': 'Héctor Andrés Romero Castro',
    'maria juliana silva valencia': 'María Juliana Silva Valencia', 'luis felipe hurtado': 'Luis Felipe Hurtado Guerra',
    'andres felipe nunez': 'Andrés Felipe Núñez', 'marcela fonseca': 'Claudia Marcela Fonseca',
    'adriana medina': 'Adriana Lucía Medina', 'adriana lucia medina': 'Adriana Lucía Medina',
    'juan david roa': 'Juan David Roa Giraldo', 'steffanie florez': 'Steffanie Flórez Mercado',
    'andrea rodriguez': 'Andrea Paola Rodríguez Mayorga', 'jaime fernandez': 'Jaime Fernández Sarmiento',
    'carolina casas certain': 'Carolina Casas Certain', 'ludwing j gallo motta': 'Ludwing Gallo Motta',
    'otto gonzalez': 'Otto Mauricio González Pardo', 'franco diaz': 'Franco Díaz',
    'lina maria nieto': 'Lina María Nieto Cubides', 'luis fernando carvajal': 'Luis Fernando Carvajal Kalil', 'juanita medina barragan de la': 'María Juanita Medina Barragán', 'luisa velez': 'Luisa Fernanda Vélez', 'marcela puin tumay': 'Sonia Marcela Puin Tumay', 'marcela puin turnay': 'Sonia Marcela Puin Tumay',
}
BAD = {'intensivo pediatrico', 'residentes de intensivo pediatrico', 'de medicina critica', 'conferencista dra', ''}

def key(n):
    return re.sub(r'[^a-z ]', '', strip_acc(n).lower()).strip()

def canon(n):
    n = re.sub(r'\s+(Coordinadora.*|de la Nacional|de Pediatría)$', '', n)
    k = key(n)
    k = re.sub(r'\s+', ' ', k)
    if k in BAD:
        return None
    return CANON.get(k, n)

# per-video
rawpd = {v['id']: v.get('pd', '') for v in raw}
vids = []
for v in raw:
    d = v['d']
    names = MANUAL.get(v['id']) or names_from(d)
    vids.append(dict(id=v['id'], t=v['t'], dur=v['dur'], views=v['views'], date=v['pd'][:10], d=d,
                     names=names, u=MANUAL_UNI.get(v['id'], uni(d)), r=role(d)))

# playlists
vp = collections.defaultdict(list)
for k, ids in pl.items():
    for i in ids:
        vp[i].append(k)

def series(v):
    t = strip_acc(v['t']).lower()
    p = vp.get(v['id'], [])
    if 'Reunión InterUCIPS Medellin' in p or re.search(r'antioqu|medellin', t):
        return 'interucips'
    if 'Reunión Mensual UCIP Colombia' in p or re.search(r'inter ?ucip|reunion mensual', t):
        return 'interucip'
    if 'Charlas externas de nuestros profesores' in p:
        return 'externas'
    if 'curso' in t or 'fisiologia' in t:
        return 'curso'
    return 'externas'

MODMAP = {'Modulo Pulmonar': 'Pulmonar', 'Modulo Cardiovascular': 'Cardiovascular', 'Gases sanguíneos': 'Gases y ácido-base',
          'Electrolitos': 'Líquidos y electrolitos', 'Renal': 'Renal', 'Neurocrítico': 'Neurocrítico',
          'Farmacologia': 'Farmacología y toxicología', 'Modulo gastrointestinal UCIP': 'Gastrointestinal y nutrición',
          'Desordenes endocrinos UCIP': 'Endocrino', 'Hematologia': 'Hematología', 'Oncohemato': 'Oncología',
          'Respuesta inmune': 'Respuesta inmune', 'Bioetica': 'Bioética y cuidado paliativo',
          'Ultrasonido sistémico critico': 'Ultrasonido'}

def module(v):
    t = strip_acc(v['t']).lower()
    for p in vp.get(v['id'], []):
        if p in MODMAP:
            m = MODMAP[p]
            # la lista de oncohematología mezcla los dos módulos: lo hematológico va a Hematología
            if m == 'Oncología' and re.search(r'coagul|fibrinol|hemorrag|hemofil|trombo|transfus|falcif|microangio|anemia|plaquet|anticoag', t):
                return 'Hematología'
            return m
    rules = [('Pulmonar', r'ventila|sdra|pards|pulmon|oxigen|vafo|alto flujo|asma|bronquiol|mecanica|peep'),
             ('Cardiovascular', r'choque|shock|sepsis|cardi|hemodin|vasopres|inotrop|perfusion|ecmo|arritm|vexus'),
             ('Renal', r'renal|rinon|dialisis'), ('Neurocrítico', r'neuro|cerebr|epilep|encefal|delirio|sedo'),
             ('Gastrointestinal y nutrición', r'hepat|intestin|nutric|pancrea|digest|abdominal|microbio'),
             ('Endocrino', r'cetoacid|tiroid|adrenal|endocr|glucem'), ('Hematología', r'coagul|hemat|trombo|transfus|plaquet'),
             ('Oncología', r'onco|cancer|lisis tumoral|hlh|hemofago'), ('Ultrasonido', r'ultras|ecograf|pocus'),
             ('Respuesta inmune', r'inmun|anafilax')]
    for m, r in rules:
        if re.search(r, t):
            return m
    return 'General'

def part(t):
    m = re.search(r'(?:parte\s*)?\(?\s*(\d)\s*(?:de|/)\s*(\d)\s*\)?', t, re.I)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.search(r'parte\s*(\d)', t, re.I)
    return (int(m.group(1)), 2) if m else (1, 1)

def clean_title(t):
    t = re.sub(r'\(?\s*(?:parte\s*)?\d\s*(?:de|/)\s*\d\s*\)?', '', t, flags=re.I)
    t = re.sub(r'parte\s*\d', '', t, flags=re.I)
    t = re.sub(r'(Curso\s+(de\s+)?Fisiolog[ií]a\s+(de\s+la\s+)?UCIP\.?|Reuni[oó]n\s+mensual\s+INTERUCIP(?:\s+Colombia)?|INTERUCIP|Inter\s*UCIPs?\s*(Antioquia|Medell[ií]n|Grupo Antioque[ñn]o)?|Reuni[oó]n\s+InterUCIPs?\s*(Antioquia|Medell[ií]n)?|InterUcips Grupo Antioque[ñn]o|Curso fisiolog[ií]a UCIP)', '', t, flags=re.I)
    t = re.sub(r'[\(\[]?\s*\d{1,4}[\s\-\./]\d{1,2}[\s\-\./]\d{1,4}\s*[\)\]]?', '', t)
    t = re.sub(r'\(\s*\)|\[\s*\]', '', t)
    t = re.sub(r'\s*[\.,:;\-–]+\s*$', '', t.strip())
    t = re.sub(r'\s{2,}', ' ', t).strip(' .,:;-–()')
    t = re.sub(r'\s*\.\s*$', '', t)
    t = re.sub(r'(\.?\s*s\s+(Medell[ií]n|Grupo Antioque[ñn]o|Antioquia))\s*$', '', t).strip(' .,')
    if t.count('(') > t.count(')'):
        t += ')'
    if t.isupper():
        t = t.capitalize()
    return t

for v in vids:
    v['series'] = series(v)
    v['mod'] = module(v)
    v['p'], v['of'] = part(v['t'])
    v['ct'] = clean_title(v['t'])

# group into sessions
def gk(v):
    return ' '.join(w for w in re.sub(r'[^a-z ]', ' ', strip_acc(v['ct']).lower()).split() if len(w) > 3)[:40]

sess = []
used = set()
by = collections.defaultdict(list)
for v in vids:
    by[gk(v)].append(v)
from datetime import date
def dd(s):
    return date.fromisoformat(s)
for v in sorted(vids, key=lambda x: (x['date'], x['p'])):
    if v['id'] in used:
        continue
    grp = [v]
    used.add(v['id'])
    if v['of'] > 1:
        for w in by[gk(v)]:
            if w['id'] not in used and abs((dd(w['date']) - dd(v['date'])).days) <= 15 and w['of'] > 1:
                grp.append(w)
                used.add(w['id'])
    grp.sort(key=lambda x: (x['p'], rawpd.get(x['id'], ''), x['id']))
    if not v['ct'] and sess:
        prev = [g for g in sess if g[0]['date'] == v['date']]
        if prev:
            prev[-1].extend(grp); continue
    sess.append(grp)

# extra: talleres from Pablo's emails (anonymized)
EMAIL_TALLER = {
    ('2020-05-13', 'Monitoria'): "1. ¿Cuáles asincronías se ven con más frecuencia en pediatría y qué las causa?\n2. En la curva de flujo en modos por presión, ¿qué define un tiempo inspiratorio adecuado?\n3. ¿Cómo se calcula el espacio muerto con las diferentes técnicas de capnografía?\n4. ¿Cómo se calcula el poder mecánico con monitoría convencional y cuál es su valor óptimo teórico para evitar VILI?",
    ('2020-07-15', 'choque'): "1. Describa la importancia de la glucólisis y la fermentación en la producción de ATP.\n2. ¿Cómo están constituidas las uniones celulares de la célula endotelial y cuál es su importancia?\n3. En choque, ¿cuáles son los patrones de muerte celular? ¿Cuál es la diferencia entre apoptosis, necrosis, necroptosis, ferroptosis y piroptosis?\n4. ¿Cuál es la importancia de la cinética de depuración del lactato y cómo se interpreta?\n5. ¿Cómo se evalúan clínicamente la entrega y el consumo de oxígeno?",
    ('2026-04-08', 'Alta'): "Caso: niña de 6 años (25 kg), previamente sana, con 6 días de fiebre, tos y dificultad respiratoria progresiva. Ingresa a UCIP con neumonía viral complicada y criterios de pSDRA: FC 142 lpm, FR 40 rpm, PA 90/50 mmHg, SpO2 85 % con máscara de reservorio. Tras la intubación, con FiO2 1,0: pH 7,27, pCO2 50 mmHg, pO2 55 mmHg. En modo controlado por volumen (Vt 150 mL, PEEP 10, Pmeseta 30, DP 20 cmH2O) y luego PEEP hasta 14 cmH2O, persiste con SpO2 de 80 a 82 % e índice de oxigenación muy alto. Se pasa a VAFO con presión media 22 cmH2O, 8 Hz y amplitud hasta lograr vibración adecuada; Vt oscilatorio 30 mL. A las dos horas: SpO2 92 % con FiO2 0,8, pH 7,23 y pCO2 65 mmHg.\n\n1. Desde la fisiología, explique cuál es el principal determinante de la mejoría en la oxigenación tras el inicio de la VAFO.\n2. Explique por qué persiste la hipercapnia y proponga ajustes, justificando cómo cada uno modifica la eliminación de CO2.\n3. Construya un esquema que relacione tamaño pulmonar, frecuencia oscilatoria, volumen corriente efectivo y distribución regional de la ventilación, y explique por qué la VAFO puede comportarse distinto en lactantes y adolescentes.",
}

EMO = re.compile('[\U0001F300-\U0001FAFF☀-➿️‍]')

def tidy(d):
    d = re.sub(r'#\S+', '', d)
    d = d.replace('**', '').replace('*', '')
    d = EMO.sub('', d)
    d = re.sub(r'(No olviden suscribirse.*|¡?Suscr[ií]bete.*|📺.*|youtube\.com\S*|¡?Asegúrense de suscribirse.*)', '', d, flags=re.I)
    d = re.sub(r'[ \t]+', ' ', d)
    d = re.sub(r'\n\s*\n+', '\n\n', d)
    return d.strip()

def anonymize(txt, names):
    for n in names:
        for part_ in [n] + [' '.join(n.split()[:2])]:
            txt = re.sub(re.escape(part_), 'el fellow', txt, flags=re.I)
    return txt

# accent-variant merge
def nacc(x): return sum(1 for c in x if c in 'áéíóúñÁÉÍÓÚÑ')
best = {}
for v in vids:
    for n in v['names']:
        c = canon(n)
        if c:
            k = key(c)
            if k not in best or nacc(c) > nacc(best[k]): best[k] = c
_canon = canon
def canon(n):
    c = _canon(n)
    return best.get(key(c), c) if c else None

out = []
for g in sess:
    v1 = g[0]
    allnames = []
    for v in g:
        for n in v['names']:
            c = canon(n)
            if c and c not in allnames:
                allnames.append(c)
    u = next((v['u'] for v in g if v['u']), '')
    r = next((v['r'] for v in g if v['r']), '')
    desc1 = tidy(v1['d'])
    taller = ''
    for v in g[1:]:
        tdesc = tidy(v['d'])
        if re.search(r'taller|caso|pregunta|\?', tdesc, re.I) and len(tdesc) > 60:
            taller = tdesc
    if not taller and len(g) == 1 and re.search(r'^\s*(Taller|Caso)', desc1):
        pass
    for (dt, kw), txt in EMAIL_TALLER.items():
        if v1['date'] == dt and kw.lower() in v1['ct'].lower() and not taller:
            taller = (taller + '\n\n' if taller else '') + txt
    taller = anonymize(taller, allnames)
    # description: drop lines naming presenter (shown separately)
    year = int(v1['date'][:4])
    out.append(dict(
        t=v1['ct'], date=v1['date'], y=year, s=v1['series'], m=v1['mod'], n=allnames, u=u, r=r,
        v=[[v['id'], v['dur'], v['views'], v['p']] for v in g],
        d=desc1[:700], tl=taller[:3200]))

out = [o for o in out if o['n']]
json.dump(out, open('sessions.json', 'w'), ensure_ascii=False)
cnt = collections.Counter(n for s in out for n in s['n'])
print('sessions', len(out), 'videos', sum(len(s['v']) for s in out))
print('no name', sum(1 for s in out if not s['n']))
print('with taller', sum(1 for s in out if s['tl']))
print(collections.Counter(s['s'] for s in out))
print(collections.Counter(s['m'] for s in out))
print(len(cnt)); print(sorted(cnt.items()))
