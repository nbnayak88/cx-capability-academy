(function(){
const root=document.getElementById('app'),d=document.body.dataset;
const el=(t,a,...c)=>{const n=document.createElement(t);for(const k in a||{}){if(k.startsWith('on'))n[k]=a[k];else n.setAttribute(k,a[k])}n.append(...c.filter(x=>x!=null));return n};
const get=async(u,type)=>{const r=await fetch(u);if(!r.ok)throw new Error(u+' '+r.status);return r[type]()};
const table=(rows,onsort)=>{const t=el('table');t.append(el('thead',0,el('tr',0,...rows[0].map((h,i)=>el('th',{scope:'col',onclick:()=>onsort&&onsort(i)},String(h))))),el('tbody',0,...rows.slice(1).map(r=>el('tr',0,...rows[0].map((_,i)=>el('td',0,String(r[i]??'')))))));return el('div',{class:'scroll'},t)};
const parseCSV=s=>{const out=[];let row=[],f='',q=false;s=s.replace(/^﻿/,'');for(let i=0;i<s.length;i++){const c=s[i];if(q){if(c=='"'){if(s[i+1]=='"'){f+='"';i++}else q=false}else f+=c}else if(c=='"')q=true;else if(c==','){row.push(f);f=''}else if(c=='\n'){row.push(f.replace(/\r$/,''));out.push(row);row=[];f=''}else f+=c}if(f||row.length){row.push(f);out.push(row)}return out};
const save=(name,text)=>{const a=el('a',{href:URL.createObjectURL(new Blob([text],{type:'text/csv'})),download:name});a.click()};
async function readXlsx(u){
  const z=await JSZip.loadAsync(await get(u,'arrayBuffer'));
  const xml=async p=>z.file(p)?new DOMParser().parseFromString(await z.file(p).async('string'),'application/xml'):null;
  const tags=(n,t)=>[...n.getElementsByTagName(t)];
  const ss=await xml('xl/sharedStrings.xml'),strings=ss?tags(ss,'si').map(s=>tags(s,'t').map(t=>t.textContent).join('')):[];
  const wb=await xml('xl/workbook.xml'),rels=await xml('xl/_rels/workbook.xml.rels');
  const target=Object.fromEntries(tags(rels,'Relationship').map(r=>[r.getAttribute('Id'),r.getAttribute('Target')]));
  const col=r=>[...r.replace(/\d/g,'')].reduce((n,c)=>n*26+c.charCodeAt(0)-64,0)-1;
  const sheets=[];
  for(const s of tags(wb,'sheet')){
    const x=await xml('xl/'+target[s.getAttribute('r:id')].replace(/^\/?(xl\/)?/,''));
    const rows=tags(x,'row').map(r=>{const o=[];for(const c of tags(r,'c')){const v=tags(c,'v')[0],t=c.getAttribute('t');o[col(c.getAttribute('r'))]=t=='s'?strings[+v.textContent]:t=='inlineStr'?c.textContent:v?v.textContent:''}return Array.from(o,v=>v??'')}).filter(r=>r.some(v=>v!==''));
    sheets.push({name:s.getAttribute('name'),rows});
  }
  return sheets;
}
const views={
 async sheets(){
  const sheets=await readXlsx(d.file);let cur=0,q='',sort=null,page=0;
  const tabs=el('div',{class:'tabs',role:'tablist'}),body=el('div'),info=el('p');
  const search=el('input',{type:'search',placeholder:'Search this sheet','aria-label':'Search this sheet',oninput:e=>{q=e.target.value.toLowerCase();page=0;draw()}});
  const rows=()=>{const r=sheets[cur].rows,head=r[0]||[''],width=Math.max(...r.map(x=>x.length),1);let b=r.slice(1).filter(x=>!q||x.join(' ').toLowerCase().includes(q));if(sort)b=[...b].sort((a,c)=>String(a[sort[0]]).localeCompare(String(c[sort[0]]),undefined,{numeric:true})*sort[1]);return [Array.from({length:width},(_,i)=>head[i]??''),...b]};
  function draw(){
   tabs.replaceChildren(...sheets.map((s,i)=>el('button',{role:'tab','aria-selected':i==cur,onclick:()=>{cur=i;sort=null;page=0;draw()}},`${s.name} (${Math.max(s.rows.length-1,0)})`)));
   const all=rows(),n=all.length-1,pages=Math.max(1,Math.ceil(n/50));page=Math.min(page,pages-1);
   info.replaceChildren(`${sheets[cur].name}: ${n} rows, page ${page+1} of ${pages} `,el('button',{class:'btn',onclick:()=>{page=Math.max(0,page-1);draw()}},'Previous'),el('button',{class:'btn',onclick:()=>{page=Math.min(pages-1,page+1);draw()}},'Next'));
   body.replaceChildren(table([all[0],...all.slice(1+page*50,51+page*50)],i=>{sort=[i,sort&&sort[0]==i?-sort[1]:1];draw()}));
  }
  const csv=el('button',{class:'btn dk',onclick:()=>save(sheets[cur].name+'.csv','﻿'+rows().map(r=>r.map(v=>'"'+String(v??'').replace(/"/g,'""')+'"').join(',')).join('\r\n'))},'Download this sheet as CSV');
  root.append(search,csv,tabs,info,body);draw();
 },
 async prompts(){
  const [head,...rows]=parseCSV(await get(d.file,'text'));const ix=n=>head.indexOf(n);let shown=40;
  const q=el('input',{type:'search',placeholder:'Search prompts','aria-label':'Search prompts'});
  const pick=(label,col)=>{const s=el('select',{'aria-label':label},el('option',{value:''},label+': all'),...[...new Set(rows.map(r=>r[ix(col)]))].filter(Boolean).sort().map(v=>el('option',{value:v},v)));s.dataset.col=ix(col);return s};
  const sels=[pick('Category','Category'),pick('Stage','Stage or phase'),pick('Owner','Owner')],info=el('p'),list=el('div');
  const more=el('button',{class:'btn',onclick:()=>{shown+=40;draw()}},'Show more');
  function draw(){
   const m=rows.filter(r=>(!q.value||r.join(' ').toLowerCase().includes(q.value.toLowerCase()))&&sels.every(s=>!s.value||r[s.dataset.col]==s.value));
   info.textContent=`${m.length} of ${rows.length} prompts (showing ${Math.min(shown,m.length)})`;
   list.replaceChildren(...m.slice(0,shown).map(r=>el('details',0,el('summary',0,`${r[ix('Prompt ID')]} ${r[ix('Title')]}`,el('span',{class:'chip'},r[ix('Category')])),el('pre',0,r[ix('Prompt')]),el('p',0,'Expected output: '+r[ix('Expected output')]),el('p',0,'Human check: '+r[ix('Human check')]),el('button',{class:'btn',onclick:e=>{navigator.clipboard.writeText(r[ix('Prompt')]);e.target.textContent='Copied'}},'Copy prompt'))));
   more.hidden=m.length<=shown;
  }
  const md=el('button',{class:'btn',onclick:()=>save(d.file.replace(/csv$/,'md'),rows.map(r=>`## ${r[ix('Prompt ID')]} ${r[ix('Title')]}\n\nCategory: ${r[ix('Category')]} · Stage or phase: ${r[ix('Stage or phase')]} · Linked: ${r[ix('Linked item')]}\n\n${r[ix('Prompt')]}\n\nHuman check: ${r[ix('Human check')]}`).join('\n\n')+'\n')},'Download library (.md)');
  [q,...sels].forEach(x=>x.oninput=()=>{shown=40;draw()});root.append(md,el('br'),q,...sels,info,list,more);draw();
 },
 async skills(){
  const z=await JSZip.loadAsync(await get(d.file,'arrayBuffer'));
  const items=await Promise.all(Object.keys(z.files).filter(n=>n.endsWith('SKILL.md')).sort().map(async n=>({name:n.split('/')[0],text:await z.file(n).async('string')})));
  const q=el('input',{type:'search',placeholder:'Search skills','aria-label':'Search skills',oninput:draw}),list=el('div'),info=el('p');
  function draw(){const m=items.filter(i=>(i.name+i.text).toLowerCase().includes(q.value.toLowerCase()));info.textContent=`${m.length} of ${items.length} skills`;list.replaceChildren(...m.map(i=>el('details',0,el('summary',0,i.name),el('pre',0,i.text),el('button',{class:'btn',onclick:()=>save(i.name+'-SKILL.md',i.text)},'Download this skill'))))}
  root.append(q,info,list);draw();
 },
 async deck(){
  const slides=await get(d.file,'json');let i=Math.min(Math.max((+location.hash.slice(1)||1)-1,0),slides.length-1);
  const box=el('div',{class:'slide'}),num=el('span');
  function draw(){const s=slides[i];box.replaceChildren(el('div',{class:'k'},s.kicker),el('h2',0,s.title),...(s.bullets?[el('ul',0,...s.bullets.map(b=>el('li',0,b)))]:[]),...(s.table?[table(s.table)]:[]));num.textContent=` Slide ${i+1} of ${slides.length} `;history.replaceState(null,'','#'+(i+1))}
  const go=n=>{i=Math.min(Math.max(i+n,0),slides.length-1);draw()};
  addEventListener('keydown',e=>{if(['ArrowRight',' ','PageDown'].includes(e.key)){e.preventDefault();go(1)}if(['ArrowLeft','PageUp'].includes(e.key))go(-1)});
  root.append(box,el('p',0,el('button',{class:'btn',onclick:()=>go(-1)},'Previous'),el('button',{class:'btn',onclick:()=>go(1)},'Next'),el('button',{class:'btn dk',onclick:()=>box.requestFullscreen&&box.requestFullscreen()},'Full screen'),num));draw();
 },
 async doc(){
  const blocks=await get(d.file,'json'),toc=el('ol'),body=el('div');let n=0;
  for(const b of blocks){
   if(b.h){const id='s'+(++n);toc.append(el('li',0,el('a',{href:'#'+id},b.h)));body.append(el('h2',{id},b.h))}
   else if(b.p)body.append(el('p',0,b.p));
   else if(b.table)body.append(table(b.table));
   else if(b.csv){const r=parseCSV(await get(b.csv,'text'));const h=el('details',0,el('summary',0,`Show all ${r.length-1} requirements`));h.ontoggle=()=>{if(h.open&&h.children.length==1)h.append(table(r))};body.append(h)}
  }
  root.append(el('button',{class:'btn dk',onclick:()=>print()},'Print or save as PDF'),el('h3',0,'Contents'),toc,body);
 }
};
views[d.kind]().catch(e=>root.append(el('p',0,'This viewer could not load its file. Use the download button instead. ('+e.message+')')));
})();
