// Testa a medição com IDs falsos e sem rede externa: nada antes do aceite, conversões do Ads e eventos da Meta depois, nada na recusa.
// Uso: python3 -m http.server 8765 (na raiz) e, em outro terminal, node tools/testar-medicao.js
const {chromium}=require('playwright');const assert=require('assert');
(async()=>{const b=await chromium.launch();
async function run(cfg, acao){
  const ctx=await b.newContext({viewport:{width:390,height:844}});const p=await ctx.newPage();const ext=[];const errs=[];
  p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/*',r=>{const u=r.request().url();if(!u.startsWith('http://localhost')){ext.push(u.split('?')[0]);return r.abort();}
    if(u.endsWith('/config.js'))return r.fulfill({contentType:'application/javascript',body:'window.RS_CONFIG='+JSON.stringify(cfg)});r.continue();});
  await p.goto('http://localhost:8765/pba/odontologia/?gclid=TESTE123&utm_source=google',{waitUntil:'load'});
  const txt=await p.textContent('.consent p').catch(()=>null);
  const antes=[...ext];
  if(acao) await p.click(`.consent [data-c="${acao}"]`);
  await p.evaluate(()=>{window.open=()=>null});
  await p.click('a.lp-hero-cta');
  await p.fill('#cidade','Divinópolis');await p.selectOption('#uf','MG');await p.selectOption('#situacao',{index:1});await p.selectOption('#planta',{index:1});await p.check('#privacidade');
  await p.evaluate(()=>document.getElementById('leadForm').requestSubmit());
  await p.waitForTimeout(300);
  const r=await p.evaluate(()=>({dl:(window.dataLayer||[]).map(a=>JSON.stringify([...a])).filter(x=>/conversion|config|consent/.test(x)),fb:(window.fbq&&window.fbq.queue||[]).map(a=>[...a].slice(0,2).join(':'))}));
  await ctx.close();return {txt,antes,ext:[...new Set(ext)],errs,...r};
}
const FULL={whatsappNumber:'5537998287505',gaId:'G-TESTE',adsId:'AW-123',adsLabelWhatsapp:'LW',adsLabelForm:'LF',metaPixelId:'111222333'};
let r=await run(FULL,'granted');console.log(JSON.stringify(r,null,1));
assert.deepStrictEqual(r.antes,[]); assert(r.dl.some(x=>x.includes('AW-123/LW'))&&r.dl.some(x=>x.includes('AW-123/LF'))); assert(r.fb.includes('track:Contact')&&r.fb.includes('track:Lead')&&r.fb.includes('track:PageView'));
r=await run(FULL,'denied');console.log('recusa',JSON.stringify(r));assert.deepStrictEqual(r.ext,[]);assert.deepStrictEqual(r.dl,[]);
r=await run({whatsappNumber:'5537998287505',gaId:'G-TESTE',adsId:'',metaPixelId:''},null);console.log('so GA, aviso:',r.txt);assert.deepStrictEqual(r.ext,[]);
r=await run({whatsappNumber:'5537998287505',gaId:'G-TESTE',adsId:'',metaPixelId:''},'granted');console.log('so GA aceito',JSON.stringify(r.ext),r.fb);assert(r.ext.every(u=>u.includes('googletagmanager')));
console.log('OK');await b.close();})().catch(e=>{console.error(e);process.exit(1)});
