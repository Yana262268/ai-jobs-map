'use strict';
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const paths={
 search:'M20.5 20.5 16 16M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0',
 bookmark:'M6 3h12a1 1 0 0 1 1 1v17l-7-4.2L5 21V4a1 1 0 0 1 1-1Z',
 moon:'M20.8 14.2A9.2 9.2 0 0 1 9.8 3.1a9.2 9.2 0 1 0 11 11.1Z',
 sun:'M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0 M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19m0-14-1.5 1.5m-11 11L5 19',
 map:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Zm-5 0a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
 bag:'M3 7h18c.6 0 1 .4 1 1v11a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1ZM8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M2 12q10 4 20 0m-10 1v3',
 down:'M6 9l6 6 6-6',right:'m9 5 7 7-7 7',left:'m15 5-7 7 7 7',
 filter:'M3 7h4m4 0h10M3 17h11m4 0h3M11 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0ZM18 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z',
 reset:'M3 4v6h6m-6 0a9 9 0 1 1 2 8',
 sort:'M4 6h11M4 11h8M4 16h5M18 5v15m-3-3 3 3 3-3',
 grid:'M3 3h7v7H3zm11 0h7v7h-7zM3 14h7v7H3zm11 0h7v7h-7z',
 list:'M3 5h1m5 0h12M3 12h1m5 0h12M3 19h1m5 0h12',
 globe:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM2 12h20m-10-10c-6 5-6 15 0 20 6-5 6-15 0-20Z',
 laptop:'M4 17V5h16v12M2 17h20l-1 3H3Z',
 link:'M10 13a5 5 0 0 0 7 .1l3-3a5 5 0 1 0-7-7l-1.2 1.2M14 11a5 5 0 0 0-7-.1l-3 3a5 5 0 1 0 7 7l1.2-1.2',
 close:'M6 6l12 12M6 18 18 6',check:'m4 12 5 5L20 6',
 building:'M4 21V3h12v18M16 9h5v12H2m6-14h.1m4 0h.1M8 11h.1m4 0h.1M8 15h.1m4 0h.1',
 pin:'M3 20h18M5 20V8l7-5 7 5v12M9 20v-7h6v7',
 time:'M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0ZM12 6.5V12l4 2',
 fire:'M13 2c1 6-6 6-4 12-2-1-3-3-3-4-6 9 3 13 8 11 7-2 8-10 2-14 1 3-1 5-2 5 2-4 1-8-1-10Z'
};
const ic=(name,n=18)=>`<svg class="icon ${name}" width="${n}" height="${n}" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name]}"/></svg>`;
$$('[data-icon]').forEach(x=>x.outerHTML=ic(x.dataset.icon));
const esc=v=>String(v??'').replace(/[<>&'"]/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;',"'":'&#39;','"':'&quot;'}[c]));
const fmt=n=>n.toLocaleString('en-US');
const {jobs,date}=window.JOB_DATA;
const categories=['产品经理','运营内容','市场营销','销售商务','工程技术','算法研究','设计创意','数据标注','人事职能','其他岗位'];
const homeCities={北京:'beijing',上海:'shanghai',深圳:'shenzhen',杭州:'hangzhou',广州:'guangzhou',成都:'chengdu',南京:'nanjing',武汉:'wuhan',苏州:'suzhou',西安:"xi'an|xian",香港:'hong kong',长沙:'changsha',合肥:'hefei',大连:'dalian',厦门:'xiamen',重庆:'chongqing',天津:'tianjin',青岛:'qingdao',珠海:'zhuhai',东莞:'dongguan',无锡:'wuxi',宁波:'ningbo',济南:'jinan',海口:'haikou',福州:'fuzhou',佛山:'foshan',郑州:'zhengzhou',南昌:'nanchang',昆明:'kunming',沈阳:'shenyang',澳门:'macau',台北:'taipei'};
const abroad={新加坡:'singapore',东京:'tokyo',首尔:'seoul',伦敦:'london',巴黎:'paris',纽约:'new york|nyc',旧金山:'san francisco|sf office',山景城:'mountain view',帕洛阿尔托:'palo alto|帕罗奥图',圣马特奥:'san mateo',圣何塞:'san jose',洛杉矶:'los angeles',多哈:'doha',西雅图:'seattle',华盛顿:'washington dc|washington, dc',奥斯汀:'austin',波士顿:'boston',芝加哥:'chicago',都柏林:'dublin',柏林:'berlin',慕尼黑:'munich',米兰:'milan',马德里:'madrid',多伦多:'toronto',蒙特利尔:'montreal|montréal',悉尼:'sydney',班加罗尔:'bangalore|bengaluru',孟菲斯:'memphis',霍桑:'hawthorne',布法罗:'buffalo',罗切斯特:'rochester',明尼阿波利斯:'minneapolis',卢伯克:'lubbock',南海文:'southaven',巴斯特罗普:'bastrop',星城:'starbase',温哥华:'vancouver',迪拜:'dubai',苏黎世:'zurich|zürich',阿姆斯特丹:'amsterdam',硅谷:'silicon valley'};
const matches=Object.entries({...homeCities,...abroad}).map(([k,v])=>[k,new RegExp(k+'|\\b(?:'+v+')\\b','i')]);
const inCity=(j,city)=>j.cities.includes(city);
const companies=new Map(), indexed=new Map();
const companyAliases={'月之暗面':'kimi moonshot','阶跃星辰':'stepfun','智谱 AI':'zhipu glm','阿里巴巴':'qwen 通义 alibaba','DeepSeek':'深度求索','字节跳动':'bytedance 豆包','腾讯':'tencent','百度':'baidu','MiniMax':'海螺 稀宇科技','OpenAI':'ChatGPT','Anthropic':'Claude'};
const logos={'月之暗面':'kimi-color','阶跃星辰':'stepfun-color','智谱 AI':'zhipu-color','阿里巴巴':'alibaba-color','DeepSeek':'deepseek-color','字节跳动':'bytedance-color','MiniMax':'minimax-color','OpenAI':'openai','Anthropic':'anthropic','百川智能':'baichuan-color','腾讯':'tencent-color'};
const featured=['21291','21717','21842','21406','19051','d36c2b1fcfc4dd','21591','17179'];
function norm(t){return t.toLowerCase().replace(/[\s·（）()]/g,'')}
for(let j of jobs){
 if(!companies.has(j.company))companies.set(j.company,[]);
 companies.get(j.company).push(j);indexed.set(j.id,j);
 j.cities=matches.filter(([,match])=>match.test(j.loc)).map(([name])=>name);
 j.words=norm([j.title,j.company,companyAliases[j.company],j.loc,j.category,j.hint,j.typ,j.types.join(' '),j.remote?'远程 remote':'',j.overseas?'海外':'国内',j.summary,j.cities.join(' ')].join(' '));
 let idx=Math.max(featured.indexOf(j.url.split('/').pop()),featured.indexOf(j.id));
 j.score=idx===-1?0:100-idx;
}
const byDate=(a,b)=>(b.date||'').localeCompare(a.date||'');
const loadPref=(k,def)=>{try{return JSON.parse(localStorage.getItem('tieai-'+k))??def}catch{return def}};
const savePref=(k,v)=>{try{localStorage.setItem('tieai-'+k,JSON.stringify(v));return true}catch{return false}};
const saved=new Set(loadPref('jobs',[]).filter(id=>indexed.has(id)));
const defaults=()=>({section:'jobs',q:'',city:'',company:'',region:'全部',sort:'match',page:1,type:[],category:[],period:[],pay:[]});
let st=defaults(),view=loadPref('view','grid'),filtered=[],timer,night=loadPref('night',false);
const perPage=16,$hero=$('#hero'),$other=$('#other'),$workspace=$('#workspace'),$panel=$('#filterPanel'),$dialog=$('#detail'),$drawer=$('#filters');
function msg(t){let el=$('#toast');clearTimeout(timer);el.textContent=t;el.classList.add('show');timer=setTimeout(()=>el.classList.remove('show'),2200)}
function theme(){
 try { if (window.paintSky) window.paintSky(night); } catch (error) { console.warn('Decorative sky unavailable', error); }
 document.documentElement.classList.toggle('dark',night);
 const b=$('#theme');b.title='切换至'+(night?'浅':'深')+'色模式';b.setAttribute('aria-label',b.title);b.innerHTML=ic(night?'sun':'moon',20)
}
$('#theme').onclick=()=>{night=!night;theme();savePref('night',night)};theme();
function syncCities(){
 const available=new Set();
 for(const j of jobs){
  if(!regions[st.region](j)||st.type.length&&!st.type.some(t=>j.types.includes(t))||st.section==='saved'&&!saved.has(j.id)||st.company&&j.company!==st.company)continue;
  j.cities.forEach(c=>{
   if(st.region==='国内'&&!(c in homeCities)||st.region==='海外'&&!(c in abroad))return;
   available.add(c)
  });
 }
 if(!available.has(st.city))st.city='';
 const opts='<option value="">全部城市</option>'+[['国内',homeCities],['海外',abroad]].map(([label,group])=>{
  const cities=Object.keys(group).filter(c=>available.has(c));
  return cities.length?'<optgroup label="'+label+'">'+cities.map(c=>'<option>'+c+'</option>').join('')+'</optgroup>':'';
 }).join('');
 for(const el of [$('#city'),$('#panelCity')]){
  if(!el)continue;
  if(el._options!==opts){el.innerHTML=opts;el._options=opts}
  el.value=st.city;
 }
}

$('#stats').innerHTML=`<span>汇集 </span><strong>${fmt(companies.size)}</strong> 家公司 · <strong>${fmt(jobs.length)}</strong> 个<span>工作</span>机会`;
$('#updated').textContent='数据整理于 '+date.replaceAll('-','.');
$('#hot').innerHTML='热门搜索'+['Agent','产品经理','运营','大模型','国内实习','海外实习'].map(x=>`<button data-hot="${x}">${x}</button>`).join('');
function logo(name){
 let file=Object.hasOwn(logos,name)&&logos[name],h=name.codePointAt(0)%6;
 return file?`<span class="logo"><img src="${window.JOB_LOGOS?.[file] || 'logos/'+file+'.svg'}" alt=""></span>`:`<span class="logo palette${h}">${esc([...name][0].toUpperCase())}</span>`;
}
function mark(j){
 let b=saved.has(j.id);return `<button class="save iconbtn" data-save="${j.id}" aria-pressed="${b}" title="${b?'取消收藏':'收藏岗位'}" aria-label="${b?'取消收藏':'收藏'} ${esc(j.title)}">${ic('bookmark',21)}</button>`
}
function stamp(j){
 if(!j.date)return '日期未标注';
 let d=j.date.slice(5).replace('-','/');
 return d+' '+esc(j.kind)
}
const roleColor=[0,2,4,5,1,3,4,2,5,6];
function tags(j){
 let parts=[`<span class="tag palette${roleColor[categories.indexOf(j.category)]}">${j.category}</span>`];
 if(j.remote)parts.push('<span class="tag remote">远程</span>');
 let tags=[['具身智能',/具身|embodied/i],['Agent',/agent|智能体/i],['大模型',/大模型|LLM\b/i],['多模态',/多模态|multimodal/i],['AI 编程',/coding|代码生成/i],['机器人',/机器人|robotics/i],['MaaS',/MaaS/i],['API',/\bapi/i],['AIGC',/aigc/i],['语音',/语音|speech/i],['海外业务',/海外/]];
 for(let [text,pattern] of tags)if(pattern.test(j.title+' '+(j.hint||'')+' '+(j.summary||''))&&parts.length<3)parts.push(`<span class="tag">${text}</span>`);
 return parts.join('')
}
function facts(j){
 return `<div class="facts"><span title="${esc(j.loc)}">${ic('map',16)}<span>${esc(j.loc)}</span></span>${j.types.length?`<span>${ic('bag',16)}${esc(j.types.join(' / '))}</span>`:''}${j.salary?`<strong title="${esc(j.salary)}">${esc(j.salary)}</strong>`:''}</div>`
}
function card(j){
 return `<article class="job">
 <div class="jobhead">${logo(j.company)}<div class="jobname"><h3><button data-job="${j.id}" title="${esc(j.title)}">${esc(j.title)}</button></h3><span>${esc(j.company)}</span></div>${mark(j)}</div>
 <div class="meta">${facts(j)}<div class="tags">${tags(j)}</div></div>
 <div class="bottom"><span>${ic('time',14)}<time>${stamp(j)}</time></span><span class="viewDetail">查看详情${ic('right',14)}</span></div>
 </article>`
}
function updateSaved(){
 let count=$('#savedCount');count.hidden=!saved.size;count.textContent=saved.size;
 $$('[data-save]').forEach(b=>{let on=saved.has(b.dataset.save);b.setAttribute('aria-pressed',on);b.title=on?'取消收藏':'收藏岗位';b.setAttribute('aria-label',b.title+' '+indexed.get(b.dataset.save).title);if(b.closest('dialog'))b.innerHTML=ic('bookmark')+(on?'已收藏':'收藏')})
}
function toggle(id){
 saved.has(id)?saved.delete(id):saved.add(id);
 let ok=savePref('jobs',[...saved]);updateSaved();
 if(st.section==='saved')render();
 let note=ok?saved.has(id)?'已加入我的收藏':'已取消收藏':'当前浏览器限制存储，收藏仅本次有效';
 if($dialog.open)$dialog.querySelector('.dialogNote').textContent=note;else msg(note)
}
function outbound(url,text,klass=''){return `<a class="${klass}" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(text)}</a>`}
function showJob(j){
 $dialog.innerHTML=`
 <div class="dialogbar"><span>${j.project?'校招项目':'岗位详情'}</span><button class="iconbtn" data-dismiss aria-label="关闭">${ic('close',22)}</button></div>
 <div class="detailbody">
 <div class="jobhead">${logo(j.company)}<div class="jobname"><h2>${esc(j.title)}</h2><button class="companylink" data-company="${esc(j.company)}">${esc(j.company)} · ${companies.get(j.company).length} 个机会</button></div></div>
 ${facts(j)}<div class="tags">${tags(j)}</div>
 ${j.summary?`<h4>工作内容</h4><p>${esc(j.summary)}</p>`:''}
 <dl>
 ${j.hint?`<dt>职位标签</dt><dd>${esc(j.hint)}</dd>`:''}
 ${j.typ?`<dt>原始类型</dt><dd>${esc(j.typ)}</dd>`:''}

 ${j.date?`<dt>${esc(j.kind)+'日期'}</dt><dd>${j.date}</dd>`:''}
 </dl>
 <p class="notice">${j.remote?'远程职位可能限定国家、时区或工作许可，请先核对申请资格。':''}${j.project?'这是一批校招岗位，具体职位和截止日期请查看项目原文。':'完整职责、申请条件及招聘状态以招聘方页面为准。'}</p>
 </div>
 <div class="dialogActions"><span class="dialogNote" role="status"></span><button class="secondary" data-save="${j.id}"></button>${outbound(j.apply||j.url,j.apply?'前往招聘官网':j.project?'查看校招项目':'查看职位与投递','primary')}</div>`;
 updateSaved();$dialog.showModal();$dialog.scrollTop=0;
}

const fields={type:['招聘类型',['实习','校招','社招','全职','兼职']],category:['职能方向',categories],pay:['薪资信息',['仅看已标薪资']],period:['来源时间',['近 3 天','近 7 天','近 30 天','近 90 天']]};
const tests={
 type:(j,v)=>j.types.includes(v),category:(j,v)=>j.category===v,pay:j=>!!j.salary,
 period:(j,v)=>j.date && (beijingDay-Date.parse(j.date))/86400000<Number(v.split(' ')[1]) && Date.parse(j.date)<=beijingDay

};
let beijingDay;
const regions={'全部':()=>true,'国内':j=>!j.overseas||j.cities.some(c=>c in homeCities),'海外':j=>j.overseas||j.cities.some(c=>c in abroad),'远程':j=>j.remote};
const current=()=>Object.keys(fields).flatMap(f=>st[f].map(v=>[f,v]));
function buildPanel(){
 $panel.innerHTML=`<div class="filtertitle"><h2>${ic('filter',19)}筛选条件</h2><button data-reset>${ic('reset',15)}重置</button></div><label class="cityFilter">工作城市<select id="panelCity" aria-label="筛选工作城市"></select></label>`+
 Object.entries(fields).map(([f,[title,values]])=>`<fieldset class="${f}"><legend>${title}</legend><div>${values.map(v=>`<label><input type="checkbox" data-field="${f}" value="${esc(v)}"><span>${esc(v)}</span>${f==='category'?`<small></small>`:''}</label>`).join('')}</div></fieldset>`).join('');
}
function render(){
 beijingDay=Math.floor((Date.now()+28800000)/86400000)*86400000;
 syncCities();
 let words=st.q.toLowerCase().split(/\s+/).map(norm).filter(Boolean);
 let base=jobs.filter(j=>(st.section!=='saved'||saved.has(j.id))&&(!st.city||inCity(j,st.city))&&(!st.company||j.company===st.company)&&words.every(w=>j.words.includes(w)));
 const groups=Object.keys(fields).filter(f=>st[f].length);
 const fits=(j,skip)=>groups.every(f=>f===skip||st[f].some(v=>tests[f](j,v)));
 const pool=base.filter(j=>fits(j));
 filtered=pool.filter(regions[st.region]);
 filtered.sort((a,b)=>(st.sort==='match'?b.score-a.score:st.sort==='salary'?Number(!!b.salary)-Number(!!a.salary):0)||byDate(a,b));
 const facets={};
 $$('[data-field]').forEach(x=>{
  let f=x.dataset.field;
  x.checked=st[f].includes(x.value);
  let small=x.parentNode.querySelector('small');
  if(!small)return;
  if(!facets[f])facets[f]=base.filter(j=>regions[st.region](j)&&fits(j,f));
  small.textContent=fmt(facets[f].filter(j=>tests[f](j,x.value)).length);
 });
 $('#regions').innerHTML=Object.keys(regions).map(k=>`<button data-region="${k}" aria-pressed="${k===st.region}">${k}${k===st.region?`<b aria-live="polite">${fmt(filtered.length)}</b>`:''}</button>`).join('');
 let pills=current();
 if(st.company)pills.unshift(['company',st.company]);
 if(st.q)pills.unshift(['q',st.q]);
 if(st.city)pills.unshift(['city',st.city]);
 $('#selection').innerHTML=pills.length?pills.map(([k,v])=>`<button data-clear="${k}" data-value="${esc(v)}"><span>${esc(v)}</span>${ic('close',14)}</button>`).join('')+`<button data-reset>清空全部</button>`:'';
 $('#sort').value=st.sort;
 $('#filterBtn').innerHTML=ic('filter',16)+'筛选'+(current().length||'');
 $('#applyFilters').textContent=`查看 ${fmt(filtered.length)} 个机会`;
 $$('[data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===view));
 st.page=Math.max(1,Math.min(st.page,Math.ceil(filtered.length/perPage)));
 let start=(st.page-1)*perPage;
 let empty=st.section==='saved'&&!saved.size;
 $('#cards').className='cards '+view;
 $('#cards').innerHTML=filtered.length?filtered.slice(start,start+perPage).map(card).join(''):`<div class="empty">${ic(empty?'bookmark':'search',36)}<h3>${empty?'还没有收藏岗位':'没有匹配的机会'}</h3>${empty?'<p>点击岗位卡片上的书签，就能保存在这里。</p><a class="primary" href="#jobs">去找工作</a>':'<p>试试更短的关键词，或减少几项筛选条件。</p><button class="primary" data-reset>重置筛选</button>'}</div>`;
 $('#pager').innerHTML=pager(filtered.length,perPage);
}
function sync(){
 $('#keyword').value=st.q;$('#city').value=st.city;
}
function pager(total,size){
 let n=Math.ceil(total/size),a=st.page;
 if(n<2)return '';
 let pages=Array.from({length:n},(_,i)=>i+1).filter(p=>p===1||p===n||Math.abs(a-p)<=1||a<=3&&p<=4||a>=n-2&&p>=n-3);
 return `<div class="pages"><button aria-label="上一页" data-page="${a-1}" ${a<=1?'disabled':''}>${ic('left',16)}</button>${pages.map((p,i)=>(p-pages[i-1]>1?'<span>…</span>':'')+`<button data-page="${p}" ${p===a?'aria-current="page"':''}>${p}</button>`).join('')}<button aria-label="下一页" data-page="${a+1}" ${a>=n?'disabled':''}>${ic('right',16)}</button></div>`;
}

function companyList(){
 let arr=[...companies].filter(([name])=>norm(name+' '+(companyAliases[name]||'')).includes(norm(st.q))).sort((a,b)=>b[1].length-a[1].length);
 let size=24;
 $('#companyCount').textContent=fmt(arr.length)+' 家公司与团队';
 $('#directory').innerHTML=arr.slice((st.page-1)*size,st.page*size).map(([name,jj])=>`<button class="firm" data-company="${esc(name)}">${logo(name)}<span><strong>${esc(name)}</strong><small>${fmt(jj.length)} 个机会 · ${esc([...new Set(jj.map(j=>j.category))].slice(0,2).join(' / '))}</small></span>${ic('right',16)}</button>`).join('')||'<p>没有找到匹配的公司，试试其他关键词。</p>';
 $('#cpager').innerHTML=pager(arr.length,size);
}
function route(next,options={}){
 if($drawer.open)$drawer.close();
 if($dialog.open)$dialog.close();
 st={...defaults(),section:next,...options};sync();
 $$('header a').forEach(a=>{if(a.hash==='#'+next)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 $hero.hidden=next!=='jobs';$workspace.hidden=!['jobs','saved'].includes(next);
 $other.innerHTML='';

 if(next==='companies'){
  $other.innerHTML=`<div class="pagehead"><h1>公司库</h1><p id="companyCount"></p><label class="query companyquery">${ic('search',20)}<input type="search" placeholder="输入公司名称" aria-label="搜索公司" id="firmName"></label></div><div class="directory" id="directory"></div><div id="cpager"></div>`;
  $('#firmName').oninput=e=>{st.q=e.target.value.trim();st.page=1;companyList()};companyList()
 }else{
  if(next==='saved')$other.innerHTML='<div class="pagehead"><h1>我的收藏</h1><p>保存在此浏览器中，仅展示本期索引里的机会。</p></div>';
  render()
 }
 window.scrollTo(0,0);
}
function openJobs(options={}){
 if(location.hash!=='#jobs')history.pushState(null,'','#jobs');route('jobs',options)
}
function refresh(){st.page=1;render()}
function reveal(){
 if($workspace.getBoundingClientRect().top<0||matchMedia('(max-width: 740px)').matches)$workspace.scrollIntoView({block:'start'})
}
$('#search').onsubmit=e=>{e.preventDefault();st.q=$('#keyword').value.trim();st.city=$('#city').value;refresh();reveal()};
$('#keyword').addEventListener('search',e=>{if(!e.target.value){st.q='';refresh()}});
$('#city').onchange=e=>{st.city=e.target.value;st.q=$('#keyword').value.trim();refresh()};
$('#sort').onchange=e=>{st.sort=e.target.value;refresh()};
$panel.onchange=e=>{
 let x=e.target,f=x.dataset.field;
 if(x.id==='panelCity'){st.city=x.value;refresh();return}
 if(f==='period')st[f]=x.checked?[x.value]:[];
 else st[f]=x.checked?[...st[f],x.value]:st[f].filter(v=>v!==x.value);
 refresh()
};
$drawer.innerHTML=`<div class="dialogbar">岗位筛选<button class="iconbtn" data-dismiss aria-label="关闭">${ic('close',22)}</button></div><button class="primary" id="applyFilters"></button>`;
$('#filterBtn').onclick=()=>{$drawer.insertBefore($panel,$('#applyFilters'));$drawer.showModal();$drawer.scrollTop=0};
$('#applyFilters').onclick=()=>{$drawer.close();reveal()};
$drawer.onclose=()=>{$workspace.prepend($panel)};
for(let d of [$drawer,$dialog])d.onclick=e=>{if(e.target===d){const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close()}};
document.addEventListener('click',e=>{
 const target=e.target.closest('button,a');if(!target)return;
 let d=target.dataset;
 if('dismiss' in d)target.closest('dialog').close();
 else if(d.save)toggle(d.save);
 else if(d.job)showJob(indexed.get(d.job));
 else if(d.company)openJobs({company:d.company});

 else if(d.hot){if(d.hot.endsWith('实习'))openJobs({region:d.hot.slice(0,2),type:['实习']});else{st.q=d.hot;sync();refresh()}reveal()}
 else if('reset' in d){st={...defaults(),section:st.section};sync();refresh()}
 else if(d.clear){let k=d.clear;st[k]=Array.isArray(st[k])?st[k].filter(x=>x!==d.value):'';sync();refresh()}
 else if(d.view){view=d.view;savePref('view',view);render()}
 else if(d.region){st.region=d.region;refresh()}
 else if(d.page){st.page=Number(d.page);if(st.section==='companies'){companyList();$('#directory').scrollIntoView()}else{render();$workspace.scrollIntoView()}}
 else if(target.hash==='#'+st.section){e.preventDefault();route(st.section)}
});
function init(){route(['#companies','#saved'].includes(location.hash)?location.hash.slice(1):'jobs')}
window.addEventListener('hashchange',init);
buildPanel();updateSaved();init();

const narrow=matchMedia('(max-width:520px)');
function hintSize(){$('#keyword').placeholder=narrow.matches?(innerWidth<370?'职位或公司':'职位、公司或技能'):'搜索职位、公司或技能关键词'}
window.addEventListener('resize',hintSize);
hintSize();
