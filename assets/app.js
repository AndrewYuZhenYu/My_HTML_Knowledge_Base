/* Reader-first, dependency-free interactions. All settings stay on the device. */
(()=>{
'use strict';
const $=id=>document.getElementById(id);
const html=document.documentElement;
const get=(key,fallback)=>{try{return localStorage.getItem('hkb:'+key)??fallback}catch(e){return fallback}};
const set=(key,val)=>{try{localStorage.setItem('hkb:'+key,String(val))}catch(e){}};
const read={
 font:Math.max(15,Math.min(26,+get('font','19')||19)),
 line:+get('line','1.85')||1.85,
 weight:Math.max(350,Math.min(600,+get('weight','400')||400)),
 tocFont:Math.max(13,Math.min(20,+get('tocFont','15')||15)),
 navFont:Math.max(12,Math.min(18,+get('navFont','14')||14)),
 codeFont:Math.max(12,Math.min(22,+get('codeFont','16')||16)),
 wide:get('wide','false')==='true',
 theme:html.dataset.theme||'light',
 fontMode:html.dataset.fontMode||'web'
};
function apply(){
 html.style.setProperty('--reading-size',read.font+'px');
 html.style.setProperty('--reading-leading',read.line);
 html.style.setProperty('--reading-weight',read.weight);
 html.style.setProperty('--toc-size',read.tocFont+'px');
 html.style.setProperty('--nav-size',read.navFont+'px');
 html.style.setProperty('--code-size',read.codeFont+'px');
 html.classList.toggle('site-wide',read.wide);
 html.dataset.theme=read.theme;
 $('fontRange').value=read.font;$('lineRange').value=read.line;
 $('fontVal').textContent=read.font+'px';$('lineVal').textContent=read.line.toFixed(2);
 if($('weightRange')){$('weightRange').value=read.weight;$('weightVal').textContent=String(read.weight)}
 if($('tocFontRange')){$('tocFontRange').value=read.tocFont;$('tocFontVal').textContent=read.tocFont+'px'}
 if($('navFontRange')){$('navFontRange').value=read.navFont;$('navFontVal').textContent=read.navFont+'px'}
 if($('codeFontRange')){$('codeFontRange').value=read.codeFont;$('codeFontVal').textContent=read.codeFont+'px'}
 $('wideToggle').textContent=read.wide?'关闭':'开启';
 const night=read.theme==='dark',label=night?'切换为日间阅读':'切换为夜间阅读';
 $('themeToggle').setAttribute('aria-label',label);$('themeToggle').title=label;
 $('themeSetting').textContent=night?'关闭':'开启';$('themeSetting').setAttribute('aria-pressed',String(night));
}
apply();
function applyFontMode(){html.dataset.fontMode=read.fontMode;$('fontMode').value=read.fontMode}
applyFontMode();
$('fontMode').onchange=e=>{read.fontMode=['web','system','legacy'].includes(e.target.value)?e.target.value:'web';set('font-mode',read.fontMode);applyFontMode()};
requestAnimationFrame(()=>html.classList.add('theme-ready'));
$('fontRange').addEventListener('input',e=>{read.font=+e.target.value;set('font',read.font);apply()});
$('lineRange').addEventListener('input',e=>{read.line=+e.target.value;set('line',read.line);apply()});
$('weightRange')?.addEventListener('input',e=>{read.weight=+e.target.value;set('weight',read.weight);apply()});
$('tocFontRange')?.addEventListener('input',e=>{read.tocFont=+e.target.value;set('tocFont',read.tocFont);apply()});
$('navFontRange')?.addEventListener('input',e=>{read.navFont=+e.target.value;set('navFont',read.navFont);apply()});
$('codeFontRange')?.addEventListener('input',e=>{read.codeFont=+e.target.value;set('codeFont',read.codeFont);apply()});
$('wideToggle').onclick=()=>{read.wide=!read.wide;set('wide',read.wide);apply()};
function theme(){read.theme=read.theme==='dark'?'light':'dark';set('theme',read.theme);apply()}
$('themeToggle').onclick=theme;$('themeSetting').onclick=theme;
$('restoreDefaults').onclick=()=>{read.font=19;read.line=1.85;read.weight=400;read.tocFont=15;read.navFont=14;read.codeFont=16;read.wide=false;read.fontMode='web';set('font-mode','web');applyFontMode();['font','line','weight','tocFont','navFont','codeFont','wide'].forEach(k=>set(k,read[k]));apply()};
const typePanel=$('typePanel');
function typography(show){
 if(show){typePanel.classList.remove('closing');typePanel.hidden=false}
 else if(!typePanel.hidden){
  if(matchMedia('(prefers-reduced-motion: reduce)').matches)typePanel.hidden=true;
  else typePanel.classList.add('closing');
 }
 $('openTypography').setAttribute('aria-expanded',String(show));
}
typePanel.addEventListener('animationend',event=>{if(event.target===typePanel&&typePanel.classList.contains('closing')){typePanel.hidden=true;typePanel.classList.remove('closing')}});
$('openTypography').onclick=()=>typography(typePanel.hidden||typePanel.classList.contains('closing'));
$('closeTypography').onclick=()=>typography(false);
let fallbackFocus=false;
function syncFocus(){
 const native=!!document.fullscreenElement,active=native||fallbackFocus,button=$('focusToggle');
 html.classList.toggle('focused',active);
 button.setAttribute('aria-pressed',String(active));
 const label=native?'退出全屏':fallbackFocus?'退出专注阅读':document.fullscreenEnabled?'进入全屏阅读':'进入专注阅读';
 button.setAttribute('aria-label',label);button.title=label;
 $('focusLabel').textContent=native?'退出全屏':fallbackFocus?'专注中':document.fullscreenEnabled?'全屏':'专注';
}
$('focusToggle').onclick=async()=>{
 if(document.fullscreenElement){await document.exitFullscreen();return}
 if(fallbackFocus){fallbackFocus=false;syncFocus();return}
 if(document.fullscreenEnabled&&document.documentElement.requestFullscreen){
  try{await document.documentElement.requestFullscreen();syncFocus();return}catch(e){}
 }
 fallbackFocus=true;syncFocus();
};
document.addEventListener('fullscreenchange',syncFocus);
syncFocus();
const mobileNav=matchMedia('(max-width:760px)'),compactToc=matchMedia('(max-width:1130px)');
const panels={left:get('leftOpen','true')!=='false',right:get('rightOpen','true')!=='false'};
const widths={left:Number(get('leftWidth',innerWidth<=1400?'280':'290')),right:Number(get('rightWidth',innerWidth<=1400?'320':'340'))};
let navDrawerOpen=false,tocDrawerOpen=false;
const pageShell=document.querySelector('.page-shell');
const handles={};
for(const side of ['left','right']){
 const handle=document.createElement('div');
 handle.className=`sidebar-resize sidebar-resize-${side}`;
 handle.setAttribute('role','separator');handle.setAttribute('aria-orientation','vertical');
 handle.setAttribute('tabindex','0');handle.setAttribute('aria-controls',side==='left'?'sidebar':'tocSidebar');
 handle.innerHTML='<span class="resize-grip" aria-hidden="true"><span class="grip-arrow"></span></span>';
 pageShell.append(handle);handles[side]=handle;
}
function widthLimits(side){
 const overlay=side==='left'?mobileNav.matches:compactToc.matches;
 const min=120;
 const other=side==='left'?(compactToc.matches||html.classList.contains('no-toc')?0:panels.right?widths.right:0):(mobileNav.matches?0:panels.left?widths.left:0);
 const max=overlay?innerWidth-32:innerWidth-other-300;
 return {min,max:Math.max(min,max)};
}
function setWidth(side,value,save=false){
 const {min,max}=widthLimits(side);
 widths[side]=Math.max(min,Math.min(max,Number.isFinite(value)?value:min));
 html.style.setProperty(side==='left'?'--left':'--right',`${widths[side]}px`);
 html.style.setProperty(side==='left'?'--nav-drawer-width':'--toc-drawer-width',`${widths[side]}px`);
 handles[side].setAttribute('aria-valuemin','0');
 handles[side].setAttribute('aria-valuemax',String(max));
 if(save)set(side+'Width',Math.round(widths[side]));
}
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)');
function isOpen(side){return side==='left'?(mobileNav.matches?navDrawerOpen:panels.left):(compactToc.matches?tocDrawerOpen:panels.right)}
function animateMainShift(change){
 const main=$('mainContent');
 const target=main?.firstElementChild;
 const canFlip=target&&target.animate&&!reduceMotion.matches&&html.classList.contains('theme-ready')&&!html.classList.contains('resizing-sidebars');
 const before=canFlip?target.getBoundingClientRect().left:0;
 change();
 if(!canFlip)return;
 const dx=before-target.getBoundingClientRect().left;
 if(Math.abs(dx)>0.5){
  target.getAnimations().forEach(a=>a.cancel());
  target.animate([{transform:`translate3d(${dx}px,0,0)`},{transform:'translate3d(0,0,0)'}],{duration:300,easing:'cubic-bezier(.22,1,.36,1)'});
 }
}
function setOpen(side,open,persist=true){
 const prev=isOpen(side);
 const applyState=()=>{
  if(side==='left'){
   if(mobileNav.matches){navDrawerOpen=open;if(open)tocDrawerOpen=false}
   else{panels.left=open;if(persist)set('leftOpen',open)}
  }else if(compactToc.matches){tocDrawerOpen=open;if(open)navDrawerOpen=false}
  else{panels.right=open;if(persist)set('rightOpen',open)}
  if(open)setWidth(side,widths[side]);
  syncPanels();
 };
 if(prev!==open&&!(side==='left'?mobileNav.matches:compactToc.matches))animateMainShift(applyState);
 else applyState();
}
for(const id of ['navToggle','tocToggle','sidebarClose'])$(id).hidden=false;
function syncPanels(){
 html.classList.toggle('left-collapsed',!mobileNav.matches&&!panels.left);
 html.classList.toggle('right-collapsed',!compactToc.matches&&!panels.right);
 html.classList.toggle('toc-drawer-open',tocDrawerOpen&&compactToc.matches);
 html.classList.toggle('nav-drawer-open',navDrawerOpen&&mobileNav.matches);
 $('sidebar').classList.toggle('open',navDrawerOpen&&mobileNav.matches);
 const shadeOpen=!!(navDrawerOpen&&mobileNav.matches||tocDrawerOpen&&compactToc.matches);
 const shade=$('mobileShade');
 shade.hidden=false;
 shade.classList.toggle('visible',shadeOpen);
 const leftVisible=mobileNav.matches?navDrawerOpen:panels.left,rightVisible=compactToc.matches?tocDrawerOpen:panels.right;
 for(const [id,open,label] of [['navToggle',leftVisible,'课程导航'],['tocToggle',rightVisible,'本页目录']]){
  const button=$(id);button.setAttribute('aria-expanded',String(open));button.setAttribute('aria-label',(open?'收起':'展开')+label);button.title=(open?'收起':'展开')+label;
 }
 for(const side of ['left','right']){
  const handle=handles[side],open=isOpen(side);
  handle.setAttribute('aria-label',`${side==='left'?'课程导航':'本页目录'}：${open?'拖动调整宽度，拖至边缘收起':'向内拖动展开'}`);
  handle.setAttribute('aria-valuenow',String(open?Math.round(widths[side]):0));
  handle.dataset.open=String(open);
 }
}
function closeMobile(){navDrawerOpen=false;tocDrawerOpen=false;syncPanels()}
function toggleLeft(){
 setOpen('left',!isOpen('left'));
 if(mobileNav.matches?navDrawerOpen:panels.left)requestAnimationFrame(revealActiveNav);
}
function toggleRight(){
 setOpen('right',!isOpen('right'));
 if(isOpen('right'))requestAnimationFrame(()=>window.dispatchEvent(new Event('toc-reveal')));
}
$('navToggle').onclick=toggleLeft;$('sidebarClose').onclick=toggleLeft;
$('tocToggle').onclick=toggleRight;
$('mobileShade').onclick=closeMobile;
function resetDrawersAtBreakpoint(){navDrawerOpen=false;tocDrawerOpen=false;syncPanels()}
for(const breakpoint of [mobileNav,compactToc]){
 if(breakpoint.addEventListener)breakpoint.addEventListener('change',resetDrawersAtBreakpoint);
 else if(breakpoint.addListener)breakpoint.addListener(resetDrawersAtBreakpoint);
}
for(const side of ['left','right']){
 const handle=handles[side];
 const rail=$(side==='left'?'sidebar':'tocSidebar');
 const padProp=side==='left'?'paddingLeft':'paddingRight';
 const clearDragStyles=()=>{
  rail.style.transform='';rail.style.opacity='';rail.style.visibility='';
  handle.style.transform='';pageShell.style[padProp]='';
 };
 handle.addEventListener('pointerdown',event=>{
  if(event.button!==0||html.classList.contains('focused')||side==='right'&&html.classList.contains('no-toc'))return;
  event.preventDefault();handle.setPointerCapture(event.pointerId);
  const start=event.clientX;let moved=false;let frame=0;let pending=start;
  const prevWidth=widths[side];
  const overlay=side==='left'?mobileNav.matches:compactToc.matches;
  html.classList.add('resizing-sidebars');
  const applyDrag=x=>{
   const {min}=widthLimits(side);
   const raw=Math.max(0,side==='left'?x:innerWidth-x);
   if(raw<min){
    setWidth(side,min);
    if(!isOpen(side))setOpen(side,true,false);
    const offset=min-raw;
    rail.style.transform=`translate3d(${side==='left'?-offset:offset}px,0,0)`;
    rail.style.opacity=String(Math.max(.12,raw/min));
    rail.style.visibility='visible';
    handle.style.transform=side==='left'
     ?`translate3d(${Math.max(0,raw-8)}px,0,0)`
     :`translate3d(${-Math.max(0,raw-8)}px,0,0)`;
    if(!overlay)pageShell.style[padProp]=`${raw}px`;
   }else{
    clearDragStyles();
    setWidth(side,raw);
    if(!isOpen(side))setOpen(side,true,false);
   }
  };
  const move=e=>{
   if(Math.abs(e.clientX-start)>3)moved=true;
   if(!moved)return;
   pending=e.clientX;
   if(frame)return;
   frame=requestAnimationFrame(()=>{frame=0;applyDrag(pending)});
  };
  const finish=e=>{
   handle.removeEventListener('pointermove',move);handle.removeEventListener('pointerup',finish);handle.removeEventListener('pointercancel',finish);
   if(frame){cancelAnimationFrame(frame);frame=0}
   if(moved){
    const {min}=widthLimits(side);
    const raw=Math.max(0,side==='left'?pending:innerWidth-pending);
    html.classList.remove('resizing-sidebars');
    if(raw<68){
     // Keep previous comfortable width for the next click-to-open, and slide smoothly shut.
     if(prevWidth>=min)setWidth(side,prevWidth,true);
     clearDragStyles();
     setOpen(side,false,true);
    }else if(raw<min){
     clearDragStyles();
     setWidth(side,min,true);
     setOpen(side,true,true);
    }else{
     clearDragStyles();
     setWidth(side,raw,true);
     setOpen(side,true,true);
    }
   }else{
    clearDragStyles();
    html.classList.remove('resizing-sidebars');
    if(e.type==='pointerup')setOpen(side,!isOpen(side));
   }
  };
  handle.addEventListener('pointermove',move);handle.addEventListener('pointerup',finish);handle.addEventListener('pointercancel',finish);
 });
 handle.addEventListener('keydown',event=>{
  const outward=side==='left'?'ArrowLeft':'ArrowRight';
  const inward=side==='left'?'ArrowRight':'ArrowLeft';
  if(![outward,inward,'Home','End','Enter',' '].includes(event.key))return;
  event.preventDefault();
  if(event.key==='Enter'||event.key===' '){setOpen(side,!isOpen(side));return}
  if(event.key==='Home'){setOpen(side,false);return}
  if(event.key==='End'){setWidth(side,widthLimits(side).max,true);setOpen(side,true);return}
  if(!isOpen(side)){if(event.key===inward)setOpen(side,true);return}
  const next=widths[side]+(event.key===inward?20:-20);
  if(next<widthLimits(side).min-20)setOpen(side,false);
  else setWidth(side,next,true);
 });
}
addEventListener('resize',()=>{for(const side of ['left','right'])setWidth(side,widths[side]);syncPanels()},{passive:true});
for(const side of ['left','right'])setWidth(side,widths[side]);
syncPanels();
const groupAnims=new WeakMap();
for(const group of document.querySelectorAll('.sidebar .course-group')){
 const summary=group.querySelector('summary'),content=group.querySelector('.course-children');
 if(!summary||!content)continue;
 summary.addEventListener('click',event=>{
  if(reduceMotion.matches||!content.animate)return;
  event.preventDefault();
  const running=groupAnims.get(group);
  const currentH=content.getBoundingClientRect().height;
  if(running){running.cancel();groupAnims.delete(group)}
  const closing=group.open&&!group.dataset.closing;
  if(!closing){group.open=true;delete group.dataset.closing}else group.dataset.closing='1';
  const targetH=closing?0:content.scrollHeight;
  const startH=running?currentH:(closing?content.scrollHeight:0);
  content.style.overflow='hidden';
  const animation=content.animate(
   [{height:`${startH}px`,opacity:closing?1:0},{height:`${targetH}px`,opacity:closing?0:1}],
   {duration:240,easing:'cubic-bezier(.22,1,.36,1)'});
  groupAnims.set(group,animation);
  animation.onfinish=()=>{
   if(groupAnims.get(group)!==animation)return;
   groupAnims.delete(group);
   if(closing)group.open=false;
   delete group.dataset.closing;
   content.style.overflow='';
  };
 });
}
function setAllCourses(open){for(const group of document.querySelectorAll('.sidebar details.course-group'))group.open=open}
$('navExpandAll').onclick=()=>setAllCourses(true);
$('navCollapseAll').onclick=()=>setAllCourses(false);
const overlay=$('searchOverlay');const searchInput=$('searchInput');
let searchLoading=null,searchTimer;
function loadSearch(){
 if(window.HKB_SEARCH_INDEX)return Promise.resolve();
 if(!searchLoading)searchLoading=new Promise((resolve,reject)=>{
  const script=document.createElement('script');
  script.src=new URL('search-data.js',document.querySelector('script[src*="assets/app.js"]').src).href;
  script.onload=resolve;script.onerror=()=>{script.remove();searchLoading=null;reject(new Error('search index unavailable'))};
  document.head.append(script);
 });
 return searchLoading;
}
function searchOpen(){overlay.classList.remove('closing');overlay.hidden=false;typography(false);searchInput.focus();renderResults(searchInput.value)}
function searchClose(){
 if(overlay.hidden||overlay.classList.contains('closing'))return;
 if(reduceMotion.matches){overlay.hidden=true;return}
 overlay.classList.add('closing');
}
overlay.addEventListener('animationend',e=>{if(e.target===overlay&&overlay.classList.contains('closing')){overlay.hidden=true;overlay.classList.remove('closing')}});
$('openSearch').onclick=searchOpen;
overlay.addEventListener('click',e=>{if(e.target===overlay)searchClose()});
document.addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();searchOpen()}if(e.key==='Escape'){searchClose();typography(false);closeMobile();if(fallbackFocus){fallbackFocus=false;syncFocus()}} });
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const hrefFor=url=>{let root=new URL(document.querySelector('link[href*="assets/style.css"]').href); return new URL('../'+url,root).href};
async function renderResults(q){
 const parent=$('searchResults');let key=(q||'').trim().toLowerCase();if(!key){parent.innerHTML='<div class="search-empty">输入关键词后，可在已导入的完整课程笔记中查找知识。</div>';return}
 if(!window.HKB_SEARCH_INDEX){
  parent.textContent='正在加载搜索索引…';
  try{await loadSearch()}catch(e){parent.textContent='搜索索引加载失败，请重新输入以重试。';return}
  if(searchInput.value!==q||overlay.hidden)return;
 }
 const arr=(window.HKB_SEARCH_INDEX||[]).map(d=>{let title=(d.title||'').toLowerCase(),body=(d.text||'').toLowerCase();let a=title.indexOf(key),b=body.indexOf(key);return{...d,score:a>=0?100-a:b>=0?30-Math.min(b/20,20):0,pos:b}}).filter(d=>d.score>0).sort((a,b)=>b.score-a.score).slice(0,13);
 if(!arr.length){parent.innerHTML='<div class="search-empty">没有找到匹配的标题或正文片段。</div>';return}
 parent.innerHTML=arr.map(d=>{let text=d.text||'';let start=d.pos>=0?Math.max(0,d.pos-35):0;let snippet=text.slice(start,start+125);return `<a class="result-item" href="${esc(hrefFor(d.url))}"><strong>${esc(d.title)}</strong><small>${esc(d.page)}</small><p>${esc(snippet)}${text.length>start+125?'…':''}</p></a>`}).join('');
}
searchInput.addEventListener('input',()=>{clearTimeout(searchTimer);searchTimer=setTimeout(()=>renderResults(searchInput.value),150)});
// Keep the outline and its scroll position in sync with the reader's location.
const toc=$('pageToc');let headings=[];
try{headings=JSON.parse($('tocData').textContent)}catch(e){}
if(headings.length){
 const tracked=headings.filter(h=>document.getElementById(h.id));
 if(tracked[0]?.level===1&&tracked[0].title===document.querySelector('.page-title')?.textContent?.trim())tracked.shift();
 const linkById=new Map();
 const groups=[];
 const existingSections=toc.querySelectorAll('.toc-section');
 if(existingSections.length){
  for(const section of existingSections){
   groups.push(section);
   const link=section.querySelector(':scope > .toc-section-row > .toc-link');
   if(link&&link.dataset.headingId)linkById.set(link.dataset.headingId,link);
   const children=section.querySelector(':scope > .toc-children');
   const toggle=section.querySelector(':scope > .toc-section-row > .toc-section-toggle');
   if(toggle&&children)toggle.onclick=()=>setExpanded(section,children.hidden);
  }
 }else{
  const stack=[{level:0,children:toc}];
  function makeLink(h){
   const a=document.createElement('a');a.className=`toc-link level-${h.level}`;
   a.href=`#${h.id}`;a.dataset.headingId=h.id;a.innerHTML=h.html||esc(h.title);
   linkById.set(h.id,a);
   return a;
  }
  for(const h of tracked){
   while(stack.length>1&&stack[stack.length-1].level>=h.level)stack.pop();
   const section=document.createElement('div');section.className='toc-section';section.dataset.headingId=h.id;
   const row=document.createElement('div');row.className='toc-section-row';row.append(makeLink(h));
   const children=document.createElement('div');children.className='toc-children';children.hidden=true;
   const toggle=document.createElement('button');toggle.type='button';toggle.className='toc-section-toggle';
   toggle.setAttribute('aria-label',`收起 ${h.title} 的子目录`);toggle.setAttribute('aria-expanded','true');
   toggle.textContent='⌄';toggle.hidden=true;
   toggle.onclick=()=>setExpanded(section,children.hidden);
   row.append(toggle);section.append(row,children);
   const parent=stack[stack.length-1];parent.children.append(section);
   if(parent.section){
    const pToggle=parent.section.querySelector(':scope > .toc-section-row > .toc-section-toggle');
    const pChildren=parent.section.querySelector(':scope > .toc-children');
    pToggle.hidden=false;pToggle.setAttribute('aria-expanded','true');
    pChildren.hidden=false;parent.section.classList.add('expanded');
   }
   stack.push({level:h.level,children,section});groups.push(section);
  }
 }
 const tocAnims=new WeakMap();
 function setExpanded(group,open,animate=true){
  if(!group)return;
  const content=group.querySelector(':scope > .toc-children');
  if(!content.children.length)return;
  const prev=tocAnims.get(group);
  if(prev){prev.cancel();tocAnims.delete(group)}
  group.classList.toggle('expanded',open);
  const button=group.querySelector(':scope > .toc-section-row > .toc-section-toggle');
  button.setAttribute('aria-expanded',String(open));
  button.setAttribute('aria-label',`${open?'收起':'展开'} ${group.querySelector(':scope > .toc-section-row > .toc-link').textContent} 的子目录`);
  if(!animate||reduceMotion.matches||!content.animate){content.hidden=!open;content.style.overflow='';return}
  if(open)content.hidden=false;
  const h=content.scrollHeight;
  content.style.overflow='hidden';
  const anim=content.animate(open?[{height:'0px',opacity:0},{height:`${h}px`,opacity:1}]:[{height:`${h}px`,opacity:1},{height:'0px',opacity:0}],{duration:210,easing:'cubic-bezier(.22,1,.36,1)'});
  tocAnims.set(group,anim);
  anim.onfinish=()=>{if(tocAnims.get(group)!==anim)return;tocAnims.delete(group);if(!open)content.hidden=true;content.style.overflow=''};
 }
 $('tocExpandAll').onclick=()=>{for(const group of groups)setExpanded(group,true,false)};
 $('tocCollapseAll').onclick=()=>{for(const group of groups)setExpanded(group,false,false);sidebar.scrollTop=0};
 let currentId=toc.querySelector('.toc-link.active')?.dataset.headingId||null,currentSection=null,scheduled=false;
 const sidebar=$('tocSidebar');
 function reveal(link){
  if(!link||!link.getClientRects().length||!sidebar.getClientRects().length||html.classList.contains('focused'))return;
  const box=link.getBoundingClientRect(),side=sidebar.getBoundingClientRect();
  const top=side.top+Math.min(145,side.height*.24),bottom=side.bottom-Math.min(85,side.height*.18);
  if(box.top<top||box.bottom>bottom)sidebar.scrollTop+=box.top-side.top-side.height*.34;
 }
 function updateToc(forceReveal=false){
  scheduled=false;
  const threshold=Math.min(190,Math.max(105,innerHeight*.24));
  let current=tracked[0];
  // Headings follow document order: logarithmic layout reads on long chapters.
  let low=0,high=tracked.length-1;
  while(low<=high){
   const mid=(low+high)>>1,h=tracked[mid];
   if(document.getElementById(h.id).getBoundingClientRect().top<=threshold){current=h;low=mid+1}
   else high=mid-1;
  }
  if(!current)return;
  const changed=currentId!==current.id;
  if(changed){
   const old=linkById.get(currentId);if(old){old.classList.remove('active');old.removeAttribute('aria-current')}
   const next=linkById.get(current.id);next.classList.add('active');next.setAttribute('aria-current','location');
   const group=next.closest('.toc-section');
   currentSection=group;
   for(const node of toc.querySelectorAll('.toc-section.current'))node.classList.remove('current');
   if(group)group.classList.add('current');
   $('tocCurrent').innerHTML=next.innerHTML;
   currentId=current.id;
  }
  if(changed||forceReveal)reveal(linkById.get(current.id));
 }
 function schedule(){if(scheduled)return;scheduled=true;requestAnimationFrame(()=>updateToc())}
 window.addEventListener('scroll',schedule,{passive:true});
 window.addEventListener('resize',schedule,{passive:true});
 window.addEventListener('hashchange',schedule);
 window.addEventListener('load',schedule);
 window.addEventListener('toc-reveal',()=>updateToc(true));
 updateToc(true);
}else{toc.innerHTML='<div class="toc-foot">此页面无需页内目录。</div>';html.classList.add('no-toc');$('tocToggle').hidden=true;$('tocActions').hidden=true}

if(document.body.dataset.current==='home')$('sidebar').querySelector('.nav-home')?.classList.add('active');
function revealActiveNav(){
 const side=$('sidebar'),active=side.querySelector('.nav-sub.active,.nav-home.active');
 if(!active||!side.getClientRects().length)return;
 const a=active.getBoundingClientRect(),s=side.getBoundingClientRect();
 if(a.top<s.top+20||a.bottom>s.bottom-20)side.scrollTop+=a.top-s.top-Math.min(160,s.height*.28);
}
revealActiveNav();
// Remember last read chapter without tracking or external requests.
if(document.body.dataset.current==='note')set('lastRead',location.pathname+location.hash);
// Prefetch same-origin HTML chapters on hover or press to cut module-switching latency.
if(!navigator.connection?.saveData){
 const prefetched=new Set();let hoverTimer=0;
 const prefetch=anchor=>{
  if(!anchor||!anchor.href)return;
  let url;try{url=new URL(anchor.href,location.href)}catch(e){return}
  if(url.origin!==location.origin||url.pathname===location.pathname&&url.search===location.search)return;
  if(!url.pathname.endsWith('.html'))return;
  const key=url.origin+url.pathname+url.search;
  if(prefetched.has(key)||prefetched.size>=16)return;
  prefetched.add(key);
  const link=document.createElement('link');
  link.rel='prefetch';link.as='document';link.href=key;
  document.head.append(link);
 };
 const findLink=e=>e.target?.closest?.('.sidebar a[href], .home-empty a.course-card[href], .course-note[href], .chapter-links a[href]');
 document.addEventListener('pointerover',e=>{const a=findLink(e);if(!a)return;clearTimeout(hoverTimer);hoverTimer=setTimeout(()=>prefetch(a),65)},{passive:true});
 document.addEventListener('pointerdown',e=>{const a=findLink(e);if(a)prefetch(a)},{passive:true});
}
})();
