const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const hex=n=>[...crypto.getRandomValues(new Uint8Array(n))].map(b=>b.toString(16).padStart(2,"0")).join("").slice(0,n);
const clp=n=>new Intl.NumberFormat("es-CL",{style:"currency",currency:"CLP",maximumFractionDigits:0}).format(n);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const toast=m=>{const t=$("#toast");t.textContent=m;t.classList.add("on");clearTimeout(toast.t);toast.t=setTimeout(()=>t.classList.remove("on"),2400)};
/*__SIM__*/
if(/claude/.test(location.host))$$(".switch a").forEach(a=>{a.href=a.dataset.art});

/* ---------- cliente API: real si responde, si no, motor local ---------- */
const BASE=location.protocol.startsWith("http")&&!/claude|claudeusercontent/.test(location.host)?"/api":"http://127.0.0.1:8000";
let apiViva=null;const log=[];let sel=null,nid=0;
async function api(method,path,body,soloLocal){
  const e={id:++nid,ts:new Date(),method,path,url:BASE+path,body,status:0,res:null,ms:0,origen:"API"};
  const t0=performance.now();
  if(!soloLocal&&apiViva!==false){
    try{
      const r=await fetch(e.url,{method,headers:body!==undefined?{"Content-Type":"application/json"}:{},body:body!==undefined?JSON.stringify(body):undefined,cache:"no-store"});
      if(r.headers.get("x-horeca-proxy")||!(r.headers.get("content-type")||"").includes("json"))throw 0;
      e.status=r.status;e.res=await r.json();e.ms=Math.round(performance.now()-t0);apiViva=true;return reg(e);
    }catch{apiViva=false}
  }
  await sleep(180+Math.random()*420);
  const r=Sim.manejar(method,path,body===undefined?undefined:JSON.parse(JSON.stringify(body)));
  e.status=r.status;e.res=r.body;e.ms=Math.round(performance.now()-t0);e.origen="local";
  return reg(e);
}
function reg(e){log.push(e);if($("#dev").classList.contains("on"))drawLog();$("#dcount").textContent=log.length?`· ${log.length}`:"";return{status:e.status,data:e.res,ms:e.ms}}

/* ---------- registro API (panel lateral) ---------- */
const jh=o=>o===undefined||o===null?'<span class="mut">(vacío)</span>':esc(JSON.stringify(o,null,2)).replace(/(&quot;(?:\\.|[^&]|&(?!quot;))*?&quot;)(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d+)?/g,(m,s,c,b)=>s?(c?`<span class="k">${s}</span>${c}`:`<span class="s">${s}</span>`):b?`<span class="bo">${m}</span>`:`<span class="nn">${m}</span>`);
function drawLog(){
  $("#dlist").innerHTML=log.length?log.slice().reverse().map(e=>`<div class="row ${sel===e.id?"sel":""}" data-id="${e.id}"><span class="mut">${e.ts.toLocaleTimeString("es-CL",{hour12:false})}</span><span class="mt ${e.method}">${e.method}</span><span class="p">${esc(e.path)}</span><span class="sc c${String(e.status)[0]}">${e.status||"ERR"}</span><span class="ms">${e.ms} ms</span></div>`).join(""):'<p class="mut" style="padding:14px">Aún no hay llamadas.</p>';
  const e=log.find(x=>x.id===sel);
  $("#ddet").innerHTML=e?`<div><span class="mt ${e.method}">${e.method}</span> <code>${esc(e.url)}</code></div>
   <h5>Estado</h5><div>${e.status} · ${e.ms} ms · ${e.origen==="API"?"API FastAPI":"motor local"} · ${e.ts.toLocaleString("es-CL")}</div>
   <h5>Cuerpo de la petición</h5><pre>${jh(e.body)}</pre><h5>Respuesta</h5><pre>${jh(e.res)}</pre>
   <h5>cURL</h5><pre>${esc(`curl -s -X ${e.method} "http://127.0.0.1:8000${e.path}"`+(e.body!==undefined?` -H "Content-Type: application/json" -d '${JSON.stringify(e.body)}'`:""))}</pre>`:'<p class="mut">Selecciona una llamada.</p>';
}
const devToggle=v=>{$("#dev").classList.toggle("on",v);if(v)drawLog()};
$("#devopen").onclick=()=>devToggle(true);$("#dclose").onclick=()=>devToggle(false);
$("#dclear").onclick=()=>{log.length=0;sel=null;drawLog();$("#dcount").textContent=""};
$("#dcopy").onclick=()=>navigator.clipboard?.writeText(JSON.stringify(log,null,2)).then(()=>toast("Registro copiado"),()=>toast("No se pudo copiar"));
$("#dlist").onclick=ev=>{const r=ev.target.closest(".row");if(r){sel=+r.dataset.id;drawLog()}};
document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="l"){e.preventDefault();devToggle(!$("#dev").classList.contains("on"))}if(e.key==="Escape")devToggle(false)});
