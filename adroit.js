/* Relleno del formulario de ADROIT (podio.com/webforms/29175265/2379117). Los datos van cifrados aparte. */
(async()=>{
const ARCH='https://moisesms1999-dev.github.io/archive-/';
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ls={get:(k,d)=>{try{const v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}};
const setVal=(el,v)=>{if(!el)return false;const p=el.tagName==='TEXTAREA'?HTMLTextAreaElement.prototype:el.tagName==='SELECT'?HTMLSelectElement.prototype:HTMLInputElement.prototype;Object.getOwnPropertyDescriptor(p,'value').set.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));return el.value===v;};
const byName=n=>$('[name="fields['+n+']"]');
const selText=(el,t)=>{if(!el||!el.options)return false;const o=[...el.options].find(o=>o.textContent.trim()===t);if(!o)return false;return setVal(el,o.value);};
const b64file=(name,b64)=>{const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return new File([u],name,{type:/\.png$/i.test(name)?'image/png':'image/jpeg'});};
const fileIns=f=>$$('input[type=file][name="fields['+f+'][]"]');
const attach=async(field,files)=>{for(let i=0;i<files.length;i++){let ins=fileIns(field);if(ins.length<=i){const box=ins[ins.length-1].closest('.file-field')||ins[ins.length-1].closest('.webforms__field');const btn=box&&box.querySelector('.field-add-another');if(btn){btn.click();await sleep(200);}ins=fileIns(field);}if(!ins[i])continue;const dt=new DataTransfer();dt.items.add(b64file(files[i].name,files[i].b64));ins[i].files=dt.files;ins[i].dispatchEvent(new Event('change',{bubbles:true}));await sleep(60);}return fileIns(field).filter(i=>i.files&&i.files.length).length;};
const fill=async(C,me)=>{
 const bad=[];const chk=(n,ok)=>{if(!ok)bad.push(n);};
 setVal(byName('username'),'');
 chk('nombre',setVal(byName('title'),me.first));chk('apellidos',setVal(byName('last-name'),me.last));
 chk('tipo de usuario',selText(byName('individual-user-or-organisation'),'Individual User'));
 chk('correo',setVal($('[name="fields[email][][value]"]'),me.email));
 chk('calle',setVal(byName('street-and-house-number'),me.street));chk('ciudad',setVal(byName('town'),me.town));chk('código postal',setVal(byName('postal-code-2'),me.zip));
 chk('país',selText(byName('country-of-residence-2'),'Spain'));
 const di=$('.date-field_date_input');if(di){const [y,m,d]=C.date.split('-');setVal(di,m+'/'+d+'/'+y);await sleep(250);}
 chk('fecha',(($('[name="fields[date-of-incident][start_date]"]')||{}).value)===C.date);
 {const ri=$('.webforms__field[data-id="operator"] input[role=combobox]');if(ri){ri.focus();Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(ri,'Tumblr');ri.dispatchEvent(new Event('input',{bubbles:true}));let opt=null;for(let k=0;k<30&&!opt;k++){await sleep(150);opt=$$('[id*="-option-"]').find(o=>/Tumblr/.test(o.textContent));}if(opt){opt.dispatchEvent(new MouseEvent('mousedown',{bubbles:true}));opt.click();await sleep(200);}ri.blur();}}
 chk('plataforma',!!((byName('operator')||{}).value));
 chk('tipo de plataforma',selText(byName('category-2'),'Content Sharing'));
 chk('tipo de queja',selText(byName('type-of-complaint'),C.type));
 const ln='if-possible-please-provide-a-link-to-the-content-the-pl';const lin=()=>$$('[name="fields['+ln+'][][value]"]');
 for(let i=0;i<C.links.length;i++){let ins=lin();if(ins.length<=i){let w=ins[ins.length-1].parentElement,btn=null;for(let k=0;k<6&&w&&!btn;k++){btn=w.querySelector('.field-add-another');w=w.parentElement;}if(btn){btn.click();await sleep(200);}ins=lin();}if(ins[i])setVal(ins[i],C.links[i]);}
 chk('enlaces',lin().filter(i=>i.value).length===C.links.length);
 chk('número de ticket',setVal(byName('if-possible-please-provide-a-case-id-under-which-the-on'),C.ticket||''));
 chk('texto del caso',setVal(byName('details-of-the-case'),C.details));
 const nd=await attach('if-possible-please-provide-a-screenshot-of-the-decision',C.decision||[]);chk('imágenes de la decisión',nd===(C.decision||[]).length);
 const ne=await attach('evidence',C.evidence||[]);chk('imágenes de prueba',ne===(C.evidence||[]).length);
 chk('edad',selText(byName('age-verification-state-your-age-in-years'),'over 18'));
 setVal(byName('how-did-you-hear-about-adroit'),'I have filed complaints with ADROIT before.');
 chk('casilla de exactitud',selText(byName('accuracy-of-information'),'Yes'));
 if(C.notElsewhere)selText(byName('complaint-not-processed-elsewhere'),'Yes');
 chk('casilla de datos',selText(byName('authorisation-to-process-personal-data'),'Yes'));
 chk('casilla de reglas',selText(byName('acceptance-of-madres-rules-of-procedure'),'Yes'));
 return {bad,imgs:nd+ne};
};
window.__adroitFillCase=fill;
/* ---------- datos cifrados ---------- */
const unb=s=>{s=s.trim().replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u;};
let BIN=null;
const load=async k=>{if(!BIN)BIN=new Uint8Array(await (await fetch(ARCH+'adroit.bin?'+Date.now())).arrayBuffer());const key=await crypto.subtle.importKey('raw',unb(k),'AES-GCM',false,['decrypt']);const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:BIN.slice(0,12)},key,BIN.slice(12));return JSON.parse(new TextDecoder().decode(pt));};
/* ---------- panel ---------- */
{const o=document.getElementById('adr');if(o)o.remove();}
const el=(t,a={},...ch)=>{const e=document.createElement(t);for(const k in a){if(k==='style')e.style.cssText=a[k];else if(k.startsWith('on'))e.addEventListener(k.slice(2),a[k]);else e[k]=a[k];}ch.forEach(c=>e.append(c));return e;};
const BTN='display:block;width:100%;box-sizing:border-box;margin:10px 0;padding:18px 14px;font:bold 20px/1.25 Arial,sans-serif;color:#1a1208;background:#ff9d3c;border:0;border-radius:12px;text-align:left';
const INP='display:block;width:100%;box-sizing:border-box;margin:6px 0 12px;padding:14px;font:20px Arial,sans-serif;color:#fff;background:#2b1d0c;border:2px solid #ff9d3c;border-radius:10px';
const P='font:18px/1.4 Arial,sans-serif;color:#ffd9ad;margin:8px 0';
const panel=el('div',{id:'adr',style:'position:fixed;left:0;top:0;right:0;bottom:0;z-index:2147483647;background:#1a1208;overflow:auto;padding:16px;box-sizing:border-box'});
document.body.append(panel);
const show=(...ch)=>{panel.replaceChildren(el('div',{style:'font:bold 24px Arial,sans-serif;color:#ff9d3c;margin:0 0 6px'},'ADROIT'),...ch);panel.scrollTop=0;};
const msg=t=>el('p',{style:P},t);
const askKey=(note)=>{const inp=el('input',{type:'text',style:INP,placeholder:'Clave'});const go=async v=>{v=(v||inp.value||'').trim();if(!v)return;show(msg('Abriendo los casos…'));try{const D=await load(v);ls.set('adr_k',v);start(D);}catch(e){askKey('Esa clave no abre los casos. Cópiala entera del chat y prueba otra vez.');}};
 show(msg(note||'Primera vez: hace falta la clave que te dejé en el chat. Cópiala y pulsa el botón.'),el('button',{style:BTN,onclick:async()=>{try{const t=await navigator.clipboard.readText();go(t);}catch(e){inp.focus();}}},'Pegar la clave'),msg('O pégala aquí a mano:'),inp,el('button',{style:BTN,onclick:()=>go()},'Vale'));};
const askAddr=(D,then)=>{const a=ls.get('adr_addr',{})||{};const s=el('input',{type:'text',style:INP,value:a.street||'',autocomplete:'street-address'}),t=el('input',{type:'text',style:INP,value:a.town||D.me.town||''}),z=el('input',{type:'text',style:INP,value:a.zip||'',inputMode:'numeric'});
 show(msg('ADROIT pide tu dirección. Se pide una sola vez y se queda guardada en este móvil.'),msg('Calle y número:'),s,msg('Ciudad:'),t,msg('Código postal:'),z,el('button',{style:BTN,onclick:()=>{if(!s.value.trim()||!t.value.trim()||!z.value.trim())return;ls.set('adr_addr',{street:s.value.trim(),town:t.value.trim(),zip:z.value.trim()});then();}},'Guardar'));};
const start=D=>{const a=ls.get('adr_addr',null);if(!a||!a.street||!a.zip)return askAddr(D,()=>start(D));const done=ls.get('adr_done',[]);
 show(msg('Elige el caso. Se rellena solo, con sus imágenes.'),...D.cases.map(C=>el('button',{style:BTN+(done.includes(C.id)?';background:#7a5a33;color:#fff':''),onclick:()=>run(D,C)},C.label+(done.includes(C.id)?' (ya rellenado antes)':''))),el('button',{style:BTN+';background:#2b1d0c;color:#ffd9ad;border:2px solid #ff9d3c;font-weight:normal',onclick:()=>askAddr(D,()=>start(D))},'Cambiar la dirección'),el('button',{style:BTN+';background:#2b1d0c;color:#ffd9ad;border:2px solid #ff9d3c;font-weight:normal',onclick:()=>panel.remove()},'Cerrar'));};
const run=async(D,C)=>{show(msg('Rellenando '+C.label+'…'));const a=ls.get('adr_addr',{});let r;try{r=await fill(C,{...D.me,...a});}catch(e){r={bad:['error: '+e],imgs:0};}
 panel.remove();const d=ls.get('adr_done',[]);if(!d.includes(C.id)){d.push(C.id);ls.set('adr_done',d);}
 const bar=el('div',{id:'adr',style:'position:fixed;left:0;right:0;top:0;z-index:2147483647;background:#1a1208;border-bottom:3px solid #ff9d3c;padding:12px 14px;font:bold 18px/1.35 Arial,sans-serif;color:#ff9d3c'},r.bad.length?('No se pudo rellenar: '+r.bad.join(', ')+'. Dímelo en el chat.'):(C.label+' relleno, con '+r.imgs+' imágenes. Marca la casilla "I\'m not a robot" y pulsa "Submit my Dispute".'));
 bar.append(el('button',{style:'float:right;margin-left:10px;padding:6px 12px;font:bold 18px Arial;background:#ff9d3c;color:#1a1208;border:0;border-radius:8px',onclick:()=>bar.remove()},'X'));document.body.append(bar);
 const cap=$('.g-recaptcha')||$('iframe[src*="recaptcha"]')||$('button[type=submit]');if(cap)cap.scrollIntoView({block:'center'});};
const k=ls.get('adr_k',null);
if(!k)askKey();else{show(msg('Abriendo los casos…'));try{start(await load(k));}catch(e){askKey('La clave guardada ya no vale. Pega la nueva del chat.');}}
})();
