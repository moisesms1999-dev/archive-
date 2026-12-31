/* Relleno del formulario del Central European Appeals Hub (ceappeals.online/en/submit-a-proposal/). Los datos van cifrados aparte. */
(async()=>{
const ARCH='https://moisesms1999-dev.github.io/archive-/';
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ls={get:(k,d)=>{try{const v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}};
const F=()=>$('form.wpcf7-form');
const setVal=(el,v)=>{if(!el)return false;const p=el.tagName==='TEXTAREA'?HTMLTextAreaElement.prototype:el.tagName==='SELECT'?HTMLSelectElement.prototype:HTMLInputElement.prototype;Object.getOwnPropertyDescriptor(p,'value').set.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));return el.value===v;};
const byName=n=>$('[name="'+n+'"]',F());
const selAny=(el,vals)=>{if(!el||!el.options)return false;const o=[...el.options].find(o=>vals.includes(o.value)||vals.includes(o.textContent.trim()));return o?setVal(el,o.value):false;};
const selIdx=(el,i)=>{if(!el||!el.options||!el.options[i])return false;return setVal(el,el.options[i].value);};
const radio=(n,i)=>{const r=$$('input[type=radio][name="'+n+'"]',F())[i];if(!r)return false;if(!r.checked)r.click();return r.checked;};
const tick=n=>{const c=$('input[type=checkbox][name="'+n+'"]',F());if(!c)return false;if(!c.checked)c.click();return c.checked;};
const b64file=(name,b64)=>{const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return new File([u],name,{type:/\.png$/i.test(name)?'image/png':'image/jpeg'});};
const attach=files=>{const box=$('#mfcf7_zl_multifilecontainer');const sample=box&&$('span.mfcf7-zl-multiline-sample',box);if(!box||!sample)return 0;
 $$(':scope > p.wpcf7-form-control-wrap',box).forEach(p=>p.remove());
 const hold=document.createElement('div');hold.innerHTML=sample.innerHTML;const p=hold.firstElementChild;if(!p)return 0;box.append(p);
 const inp=$('input[type=file]',p);if(!inp)return 0;const dt=new DataTransfer();files.forEach(f=>dt.items.add(b64file(f.name,f.b64)));inp.files=dt.files;inp.dispatchEvent(new Event('change',{bubbles:true}));
 const nm=$('.mfcf7-zl-multifile-name',p);if(nm){nm.textContent=files.map(f=>f.name).join(' | ');nm.style.display='';}inp.style.display='none';p.style.display='';
 const del=$('a.mfcf7_zl_delete_file',p);if(del){del.style.display='';del.addEventListener('click',()=>p.remove());}
 return inp.files.length;};
const fill=async(C,me)=>{
 const bad=[];const chk=(n,ok)=>{if(!ok)bad.push(n);};
 chk('primera pregunta',radio('radio-vstup',0));await sleep(700);
 chk('idioma',selAny(byName('jazyk-konania'),['ENG']));
 chk('fecha de la decisión',setVal(byName('date-4491'),C.decisionDate));
 chk('fecha de tu queja',setVal(byName('date-449'),C.appealDate));
 chk('cómo contestó la plataforma',setVal(byName('text-191'),C.how));
 chk('número de ticket',setVal(byName('text-190'),C.ticket||''));
 chk('nombre',setVal(byName('text-90'),me.first));chk('apellidos',setVal(byName('text-91'),me.last));
 chk('correo',setVal(byName('your-email'),me.email));
 chk('teléfono',setVal(byName('tel-562'),me.phone));
 chk('ciudad',setVal(byName('text-mesto'),me.town));
 chk('país',selAny(byName('your-state'),['Spain','Španielsko','Španělsko']));
 chk('representante',radio('radio-zastupca',1));await sleep(300);
 chk('usuario en la plataforma',setVal(byName('text-meno-klient'),C.username));
 chk('plataforma',selAny(byName('your-select2'),[C.platform]));
 chk('tipo de decisión',selAny(byName('your-select'),[C.type])||selIdx(byName('your-select'),C.typeIdx||0));
 chk('lo que pides',setVal(byName('text-271'),C.want));
 chk('texto del caso',setVal(byName('your-message'),C.message));
 const n=attach(C.files||[]);chk('imágenes',n===(C.files||[]).length);
 chk('casilla 1',tick('acceptance-743'));chk('casilla 2',tick('acceptance-745'));chk('casilla 3',tick('acceptance-746'));
 return {bad,imgs:n};
};
window.__ceahFillCase=fill;
/* ---------- datos cifrados ---------- */
const unb=s=>{s=s.trim().replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u;};
const BINS={};let KEY='';
const dec=async(name,k)=>{if(!BINS[name]){const r=await fetch(ARCH+name+'?'+Date.now());if(!r.ok)throw new Error('no se pudo bajar '+name);BINS[name]=new Uint8Array(await r.arrayBuffer());}const B=BINS[name];const key=await crypto.subtle.importKey('raw',unb(k),'AES-GCM',false,['decrypt']);const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:B.slice(0,12)},key,B.slice(12));return JSON.parse(new TextDecoder().decode(pt));};
const load=async k=>{const D=await dec('ceah.bin',k);KEY=k;return D;};
/* ---------- panel ---------- */
{const o=document.getElementById('adr');if(o)o.remove();}
const el=(t,a={},...ch)=>{const e=document.createElement(t);for(const k in a){if(k==='style')e.style.cssText=a[k];else if(k.startsWith('on'))e.addEventListener(k.slice(2),a[k]);else e[k]=a[k];}ch.forEach(c=>e.append(c));return e;};
const BTN='display:block;width:100%;box-sizing:border-box;margin:10px 0;padding:18px 14px;font:bold 20px/1.25 Arial,sans-serif;color:#1a1208;background:#ff9d3c;border:0;border-radius:12px;text-align:left';
const INP='display:block;width:100%;box-sizing:border-box;margin:6px 0 12px;padding:14px;font:20px Arial,sans-serif;color:#fff;background:#2b1d0c;border:2px solid #ff9d3c;border-radius:10px';
const P='font:18px/1.4 Arial,sans-serif;color:#ffd9ad;margin:8px 0';
const panel=el('div',{id:'adr',style:'position:fixed;left:0;top:0;right:0;bottom:0;z-index:2147483647;background:#1a1208;overflow:auto;padding:16px;box-sizing:border-box'});
document.body.append(panel);
const show=(...ch)=>{panel.replaceChildren(el('div',{style:'font:bold 24px Arial,sans-serif;color:#ff9d3c;margin:0 0 6px'},'Central European Appeals Hub'),...ch);panel.scrollTop=0;};
const msg=t=>el('p',{style:P},t);
const askKey=(note)=>{const inp=el('input',{type:'text',style:INP,placeholder:'Clave'});const go=async v=>{v=(v||inp.value||'').trim();if(!v)return;show(msg('Abriendo el caso…'));try{const D=await load(v);ls.set('adr_k',v);start(D);}catch(e){askKey('Esa clave no abre el caso. Cópiala entera del chat y prueba otra vez.');}};
 show(msg(note||'Hace falta la clave, la misma de ADROIT. Está en el chat: cópiala y pulsa el botón.'),el('button',{style:BTN,onclick:async()=>{try{const t=await navigator.clipboard.readText();go(t);}catch(e){inp.focus();}}},'Pegar la clave'),msg('O pégala aquí a mano:'),inp,el('button',{style:BTN,onclick:()=>go()},'Vale'));};
const askMe=(D,then)=>{const a=ls.get('ceah_me',{})||{};const ph=el('input',{type:'tel',style:INP,value:a.phone||'',placeholder:'+34 …',autocomplete:'tel'}),t=el('input',{type:'text',style:INP,value:a.town||D.me.town||''});
 show(msg('Este formulario pide un teléfono y la ciudad. Se piden una sola vez y se quedan guardados en este móvil.'),msg('Teléfono, con el +34 delante:'),ph,msg('Ciudad:'),t,el('button',{style:BTN,onclick:()=>{if(!ph.value.trim()||!t.value.trim())return;ls.set('ceah_me',{phone:ph.value.trim(),town:t.value.trim()});then();}},'Guardar'));};
const start=D=>{const a=ls.get('ceah_me',null);if(!a||!a.phone||!a.town)return askMe(D,()=>start(D));const done=ls.get('ceah_done',[]);
 show(msg('Elige el caso. Se rellena solo, con sus imágenes.'),...D.cases.map(C=>el('button',{style:BTN+(done.includes(C.id)?';background:#7a5a33;color:#fff':''),onclick:()=>run(D,C)},C.label+(done.includes(C.id)?' (ya rellenado antes)':''))),el('button',{style:BTN+';background:#2b1d0c;color:#ffd9ad;border:2px solid #ff9d3c;font-weight:normal',onclick:()=>askMe(D,()=>start(D))},'Cambiar el teléfono o la ciudad'),el('button',{style:BTN+';background:#2b1d0c;color:#ffd9ad;border:2px solid #ff9d3c;font-weight:normal',onclick:()=>panel.remove()},'Cerrar'));};
const run=async(D,C)=>{show(msg(C.fbin&&!C.files?'Bajando las '+(C.nfiles||'')+' imágenes del caso. Tarda un poco, no toques nada…':'Rellenando…'));const a=ls.get('ceah_me',{});let r;try{if(C.fbin&&!C.files)C.files=await dec(C.fbin,KEY);show(msg('Rellenando…'));r=await fill(C,{...D.me,...a});}catch(e){r={bad:['error: '+e],imgs:0};}
 panel.remove();const d=ls.get('ceah_done',[]);if(!d.includes(C.id)){d.push(C.id);ls.set('ceah_done',d);}
 const bar=el('div',{id:'adr',style:'position:fixed;left:0;right:0;top:0;z-index:2147483647;background:#1a1208;border-bottom:3px solid #ff9d3c;padding:12px 14px;font:bold 18px/1.35 Arial,sans-serif;color:#ff9d3c'},r.bad.length?('No se pudo rellenar: '+r.bad.join(', ')+'. Dímelo en el chat.'):('Relleno, con '+r.imgs+' imágenes y las tres casillas marcadas. Abajo del todo: espera a que la casilla de Cloudflare se ponga en verde (si te lo pide, márcala) y pulsa "Submit".'));
 bar.append(el('button',{style:'float:right;margin-left:10px;padding:6px 12px;font:bold 18px Arial;background:#ff9d3c;color:#1a1208;border:0;border-radius:8px',onclick:()=>bar.remove()},'X'));document.body.append(bar);
 const cap=$('.cf-turnstile')||$('input[type=submit]',F());if(cap)cap.scrollIntoView({block:'center'});};
if(!F()){show(msg('No encuentro el formulario en esta página. Dímelo en el chat.'));return;}
const k=ls.get('adr_k',null);
if(!k)askKey();else{show(msg('Abriendo el caso…'));try{start(await load(k));}catch(e){askKey('La clave guardada ya no vale. Pega la del chat.');}}
})();
