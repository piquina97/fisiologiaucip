// Extracción del canal @CursodefisiologiaenUCIP. Ejecutar en cualquier página de https://www.youtube.com en el navegador integrado.
// No necesita que el panel del navegador esté visible ni descarga archivos: todo se hace con fetch y el resultado se devuelve
// como texto (gzip + base64) para que la sesión lo guarde y lo procese con canal.py.
//
// Uso, en llamadas separadas de javascript_tool:
//   1. Pegar este archivo.
//   2. window.__canal(IDS)          IDS = salida de `python3 -I canal.py ids` (ids ya conocidos). Arranca y vuelve enseguida.
//   3. window.__estado              repetir cada 20-30 s hasta que diga listo:true (unos 2 minutos para ~650 videos).
//   4. window.__b64                 el resultado; la sesión lo guarda en un archivo y se importa con `python3 -I canal.py importar <archivo>`.
window.__CANAL = 'UC6rrULmS8sdkNG1izZkFJtA';
window.__canal = (conocidos) => {
  const E = window.__estado = { listo: false, error: '', ids: 0, hechos: 0, nuevos: [], fallidos: [] };
  const fmtDur = s => { s = +s; const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60, p = n => String(n).padStart(2, '0');
    return h ? `${h}:${p(m)}:${p(x)}` : `${m}:${p(x)}`; };
  const un = s => JSON.parse('"' + s + '"');
  (async () => {
    try {
      // videos recientes por el feed RSS del canal (los 15 últimos)
      const rss = await (await fetch('/feeds/videos.xml?channel_id=' + window.__CANAL)).text();
      const recientes = [...rss.matchAll(/<yt:videoId>([^<]+)</g)].map(m => m[1]);
      if (!recientes.length) throw new Error('El feed RSS no devolvió videos');
      const ids = [...new Set([...recientes, ...(conocidos || [])])];
      E.nuevos = recientes.filter(i => !(conocidos || []).includes(i));
      E.ids = ids.length;
      const out = {}; let k = 0;
      const w = async () => { while (k < ids.length) { const id = ids[k++];
        for (let intento = 0; intento < 3; intento++) { try {
          const h = await (await fetch('/watch?v=' + id)).text();
          const vd = h.match(/"videoDetails":\{"videoId":"([^"]+)","title":"((?:[^"\\]|\\.)*)","lengthSeconds":"(\d+)"/);
          if (!vd || vd[1] !== id) { if (/"status":"(ERROR|UNPLAYABLE|LOGIN_REQUIRED)"/.test(h)) break; throw new Error('sin videoDetails'); }
          const d = h.match(/"shortDescription":"((?:[^"\\]|\\.)*)"/), pd = h.match(/"publishDate":"([^"]+)"/), vc = h.match(/"viewCount":"(\d+)"/);
          out[id] = { id, dur: fmtDur(vd[3]), t: un(vd[2]), views: vc ? vc[1] : '', pd: pd ? pd[1] : '', d: d ? un(d[1]) : '' };
          break;
        } catch (e) { await new Promise(r => setTimeout(r, 1500)); } }
        if (!out[id]) E.fallidos.push(id);
        E.hechos++; } };
      await Promise.all([1, 2, 3, 4, 5, 6].map(w));
      // listas de reproducción
      const hp = await (await fetch('/@CursodefisiologiaenUCIP/playlists')).text();
      const pids = [...new Set([...hp.matchAll(/"playlistId":"(PL[^"]+)"/g)].map(m => m[1]))]; const pl = {};
      for (const id of pids) { const p = await (await fetch('/playlist?list=' + id)).text();
        const title = ((p.match(/<title>([^<]*)<\/title>/) || [])[1] || '').replace(' - YouTube', '');
        pl[title] = [...new Set([...p.matchAll(/"videoId":"([^"]{11})"/g)].map(m => m[1]))].join(' '); }
      const videos = Object.values(out).sort((a, b) => (b.pd || '').localeCompare(a.pd || ''));
      const json = JSON.stringify({ videos, playlists: pl, fallidos: E.fallidos });
      const buf = new Uint8Array(await new Response(new Blob([json]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer());
      let s = ''; for (let i = 0; i < buf.length; i += 8192) s += String.fromCharCode(...buf.subarray(i, i + 8192));
      window.__b64 = 'CANALGZ:' + btoa(s) + ':FIN';
      Object.assign(E, { listo: true, videos: videos.length, listas: Object.keys(pl).length, tam: window.__b64.length });
    } catch (e) { E.error = String(e); E.listo = true; }
  })();
  return 'iniciado';
};
