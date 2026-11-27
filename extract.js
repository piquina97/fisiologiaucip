// Ejecutar en https://www.youtube.com/@CursodefisiologiaenUCIP/videos (navegador integrado).
// Descarga canal_fisiologia_ucip_full.json con {videos:[...], playlists:{...}}.
// Correr en tres llamadas si el tiempo de ejecución es limitado: (1) scroll, (2) descripciones, (3) playlists + descarga.
window.__step1 = async () => { let last=0,same=0; for(let i=0;i<150;i++){window.scrollTo(0,document.documentElement.scrollHeight);await new Promise(r=>setTimeout(r,1500));const n=document.querySelectorAll('ytd-rich-item-renderer').length;if(n===last){if(++same>4)break}else same=0;last=n;} 
  window.__vids=[...document.querySelectorAll('ytd-rich-item-renderer')].map(el=>{const a=el.querySelector('a[href*="watch"]');const L=el.innerText.split('\n').map(s=>s.trim()).filter(Boolean);return {id:(a.href.match(/v=([^&]+)/)||[])[1],dur:L[0],t:L[1],views:L[2]}}); return window.__vids.length; };
window.__step2 = () => { window.__desc=window.__desc||{}; const q=window.__vids.map(v=>v.id).filter(id=>!window.__desc[id]); let k=0;
  const w=async()=>{while(k<q.length){const id=q[k++];try{const h=await (await fetch('/watch?v='+id)).text();const m=h.match(/"shortDescription":"((?:[^"\\]|\\.)*)"/);const pd=h.match(/"publishDate":"([^"]+)"/);window.__desc[id]={pd:pd&&pd[1],d:m?JSON.parse('"'+m[1]+'"'):''};}catch(e){}}};
  Promise.all([1,2,3,4,5,6].map(w)); return q.length; };   // luego esperar y verificar Object.keys(window.__desc).length
window.__step3 = async () => { const h=await (await fetch('/@CursodefisiologiaenUCIP/playlists')).text(); const ids=[...new Set([...h.matchAll(/"playlistId":"(PL[^"]+)"/g)].map(m=>m[1]))]; const pl={};
  for(const id of ids){const p=await (await fetch('/playlist?list='+id)).text();const title=((p.match(/<title>([^<]*)<\/title>/)||[])[1]||'').replace(' - YouTube','');pl[title]=[...new Set([...p.matchAll(/"videoId":"([^"]{11})"/g)].map(m=>m[1]))].join(' ');}
  const videos=window.__vids.map(v=>{const x=window.__desc[v.id]||{};return {...v,pd:x.pd||'',d:x.d||''}});
  const b=new Blob([JSON.stringify({videos,playlists:pl})],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='canal_fisiologia_ucip_full.json';document.body.appendChild(a);a.click(); return videos.length; };
