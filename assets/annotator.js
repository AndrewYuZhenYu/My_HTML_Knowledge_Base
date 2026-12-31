/* Reader annotation & editing studio: rich text marks, notes, undo/redo, and private GitHub Gist sync. */
(()=>{
'use strict';
const article=document.querySelector('.reading-content');
if(!article){
 const btn=document.getElementById('annotatorToggle');if(btn)btn.hidden=true;
 const sbtn=document.getElementById('cloudSyncToggle');if(sbtn)sbtn.hidden=true;
 return;
}

const STORE_KEY='hkb:annotations:v1';
const SYNC_KEY='hkb:gist-sync:v1';
const ENABLE_KEY='hkb:annotator-enabled';
const GIST_FILE='hkb-reader-annotations.json';
const PAGE_ID=location.pathname.replace(/^\/My_HTML_Knowledge_Base\//,'/').replace(/\/index\.html$/,'/')||'/';
const PAGE_TITLE=(document.querySelector('.page-title')?.textContent||document.title||'未命名页面').trim();
const BLOCK_SELECTOR='p,li,td,th,blockquote,h1,h2,h3,h4,h5,h6,figcaption,.callout-content';
const SKIP_SELECTOR='mjx-container,svg,math,pre,code,script,style,button,input,textarea,select,.hkb-popover,.hkb-note-bubble';

const HL_COLORS=[
 {id:'yellow',label:'黄色荧光'},
 {id:'green',label:'绿色荧光'},
 {id:'blue',label:'蓝色荧光'},
 {id:'pink',label:'粉色荧光'},
];
const TEXT_COLORS=[
 {id:'red',label:'红字'},
 {id:'blue',label:'蓝字'},
 {id:'green',label:'绿字'},
 {id:'purple',label:'紫字'},
];

const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const uid=()=>'a'+Date.now().toString(36)+Math.random().toString(36).slice(2,7);
const clone=obj=>JSON.parse(JSON.stringify(obj));
const UL_LABELS={solid:'单下划线',double:'双下划线',wavy:'波浪线'};
const normalizeUnderline=v=>v===true||v==='1'||v==='solid'?'solid':(v==='double'||v==='wavy'?v:'');

function loadStore(){
 try{
  const raw=localStorage.getItem(STORE_KEY);
  if(raw){
   const parsed=JSON.parse(raw);
   if(parsed&&typeof parsed==='object'&&parsed.pages){
    parsed.history=Array.isArray(parsed.history)?parsed.history:[];
    return parsed;
   }
  }
 }catch(e){}
 return {version:1,updatedAt:0,pages:{},history:[]};
}
function saveStore(){
 store.updatedAt=Date.now();
 try{localStorage.setItem(STORE_KEY,JSON.stringify(store))}catch(e){}
}
function loadSyncCfg(){
 try{return Object.assign({token:'',gistId:'',lastSync:0,autoSync:true},JSON.parse(localStorage.getItem(SYNC_KEY)||'{}'))}
 catch(e){return {token:'',gistId:'',lastSync:0,autoSync:true}}
}
function saveSyncCfg(){
 try{localStorage.setItem(SYNC_KEY,JSON.stringify(syncCfg))}catch(e){}
}

let store=loadStore();
let syncCfg=loadSyncCfg();
let enabled=localStorage.getItem(ENABLE_KEY)!=='false';
let undoStack=[];
let redoStack=[];
let activeRange=null;
let activeAnnId=null;
let syncTimer=0;
let syncStatus='idle'; // idle | syncing | synced | error

function getPageEntries(includeDeleted=false){
 const list=store.pages[PAGE_ID]||[];
 return includeDeleted?list:list.filter(item=>!item.deleted);
}
function setPageEntries(list){
 store.pages[PAGE_ID]=list;
 saveStore();
}
function findEntry(id){
 return (store.pages[PAGE_ID]||[]).find(item=>item.id===id)||null;
}

/* ---------- Text-Quote Anchor & Safe DOM Highlighting ---------- */
function getBlocks(){
 return [...article.querySelectorAll(BLOCK_SELECTOR)].filter(el=>!el.closest(SKIP_SELECTOR));
}
function isValidTextNode(node){
 if(!node||node.nodeType!==Node.TEXT_NODE||!node.nodeValue)return false;
 const parent=node.parentElement;
 if(!parent||!article.contains(parent))return false;
 return !parent.closest(SKIP_SELECTOR);
}
function getBlockTextNodes(block){
 const nodes=[];
 const walker=document.createTreeWalker(block,NodeFilter.SHOW_TEXT,{
  acceptNode(n){return isValidTextNode(n)?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_REJECT}
 });
 let cur;
 while((cur=walker.nextNode()))nodes.push(cur);
 return nodes;
}
function getBlockPlainText(block){
 return getBlockTextNodes(block).map(n=>n.nodeValue).join('');
}
function computeAnchorFromRange(range){
 const exact=range.toString();
 if(!exact||!exact.trim())return null;
 const startEl=range.startContainer.nodeType===Node.TEXT_NODE?range.startContainer.parentElement:range.startContainer;
 const endEl=range.endContainer.nodeType===Node.TEXT_NODE?range.endContainer.parentElement:range.endContainer;
 if(!article.contains(startEl)||!article.contains(endEl))return null;
 if(startEl.closest(SKIP_SELECTOR)||endEl.closest(SKIP_SELECTOR))return null;
 const block=startEl.closest(BLOCK_SELECTOR);
 if(!block||!article.contains(block))return null;
 const blocks=getBlocks();
 const blockIndex=blocks.indexOf(block);
 const nodes=getBlockTextNodes(block);
 let offset=0,startOffset=-1,endOffset=-1;
 for(const n of nodes){
  const len=n.nodeValue.length;
  if(n===range.startContainer)startOffset=offset+range.startOffset;
  if(n===range.endContainer)endOffset=offset+range.endOffset;
  offset+=len;
 }
 const full=nodes.map(n=>n.nodeValue).join('');
 if(startOffset<0){
  startOffset=full.indexOf(exact);
  if(startOffset<0)return null;
  endOffset=startOffset+exact.length;
 }else if(endOffset<0||endOffset<=startOffset){
  endOffset=startOffset+exact.length;
 }
 const actualExact=full.slice(startOffset,endOffset)||exact;
 return {
  blockIndex,
  startOffset,
  endOffset,
  exact:actualExact,
  prefix:full.slice(Math.max(0,startOffset-24),startOffset),
  suffix:full.slice(endOffset,endOffset+24),
 };
}

function locateAnchor(anchor){
 const blocks=getBlocks();
 // 1. Fast path: same block index & exact offset match
 const tryBlock=block=>{
  if(!block)return null;
  const full=getBlockPlainText(block);
  if(anchor.startOffset>=0&&full.slice(anchor.startOffset,anchor.startOffset+anchor.exact.length)===anchor.exact){
   return {block,start:anchor.startOffset,end:anchor.startOffset+anchor.exact.length};
  }
  // Context-scored search within block
  let idx=full.indexOf(anchor.exact),best=-1,bestScore=-1;
  while(idx>=0){
   let score=0;
   if(anchor.prefix){
    const pre=full.slice(Math.max(0,idx-anchor.prefix.length),idx);
    if(pre===anchor.prefix)score+=4;
    else if(pre.endsWith(anchor.prefix.slice(-8)))score+=2;
   }
   if(anchor.suffix){
    const suf=full.slice(idx+anchor.exact.length,idx+anchor.exact.length+anchor.suffix.length);
    if(suf===anchor.suffix)score+=4;
    else if(suf.startsWith(anchor.suffix.slice(0,8)))score+=2;
   }
   if(score>bestScore){bestScore=score;best=idx}
   idx=full.indexOf(anchor.exact,idx+1);
  }
  if(best>=0)return {block,start:best,end:best+anchor.exact.length};
  return null;
 };
 if(anchor.blockIndex>=0&&anchor.blockIndex<blocks.length){
  const hit=tryBlock(blocks[anchor.blockIndex]);
  if(hit)return hit;
 }
 // 2. Fallback: scan all blocks using quote + prefix/suffix
 for(const b of blocks){
  const hit=tryBlock(b);
  if(hit)return hit;
 }
 return null;
}

function unwrapAllAnnotations(){
 const spans=[...article.querySelectorAll('span.hkb-ann')];
 for(const span of spans){
  const parent=span.parentNode;
  if(!parent)continue;
  while(span.firstChild)parent.insertBefore(span.firstChild,span);
  parent.removeChild(span);
  parent.normalize();
 }
}

function wrapTextSlice(block,start,end,entry){
 const nodes=getBlockTextNodes(block);
 let pos=0;
 const slices=[];
 for(const n of nodes){
  const len=n.nodeValue.length;
  const s=Math.max(start,pos),e=Math.min(end,pos+len);
  if(e>s)slices.push({node:n,localStart:s-pos,localEnd:e-pos});
  pos+=len;
 }
 for(const {node,localStart,localEnd} of slices){
  let target=node;
  if(localStart>0)target=target.splitText(localStart);
  if(localEnd-localStart<target.nodeValue.length)target.splitText(localEnd-localStart);
  const span=document.createElement('span');
  span.className='hkb-ann';
  span.dataset.annId=entry.id;
  if(entry.style.bold)span.dataset.bold='1';
  if(entry.style.italic)span.dataset.italic='1';
  const ul=normalizeUnderline(entry.style.underline);
  if(ul)span.dataset.underline=ul;
  if(entry.style.hl)span.dataset.hl=entry.style.hl;
  if(entry.style.color)span.dataset.color=entry.style.color;
  if(entry.note&&entry.note.trim())span.dataset.hasNote='1';
  target.parentNode.insertBefore(span,target);
  span.appendChild(target);
 }
}

function renderAllAnnotations(){
 unwrapAllAnnotations();
 const items=getPageEntries(false);
 for(const entry of items){
  const loc=locateAnchor(entry.anchor);
  if(loc)wrapTextSlice(loc.block,loc.start,loc.end,entry);
 }
 updateBadge();
 renderDrawerList();
 updateUndoRedoButtons();
}

/* ---------- History, Undo & Redo ---------- */
function recordAction(label,beforeList,afterList){
 undoStack.push({label,before:clone(beforeList),after:clone(afterList)});
 if(undoStack.length>60)undoStack.shift();
 redoStack.length=0;
 store.history.unshift({id:uid(),page:PAGE_ID,pageTitle:PAGE_TITLE,label,ts:Date.now()});
 if(store.history.length>120)store.history.length=120;
 setPageEntries(afterList);
 renderAllAnnotations();
 scheduleAutoSync();
}
function undo(){
 if(!undoStack.length)return;
 const step=undoStack.pop();
 redoStack.push(step);
 setPageEntries(clone(step.before));
 renderAllAnnotations();
 scheduleAutoSync();
 showToast('已撤销：'+step.label);
}
function redo(){
 if(!redoStack.length)return;
 const step=redoStack.pop();
 undoStack.push(step);
 setPageEntries(clone(step.after));
 renderAllAnnotations();
 scheduleAutoSync();
 showToast('已重做：'+step.label);
}

function hasAnyStyle(entry){
 const s=entry.style||{};
 return !!(s.bold||s.italic||s.underline||s.hl||s.color||(entry.note&&entry.note.trim()));
}

function applyMutation(mutator,label){
 const before=clone(getPageEntries(true));
 const after=clone(before);
 let target=null;
 if(activeAnnId){
  target=after.find(x=>x.id===activeAnnId&&!x.deleted)||null;
 }
 if(!target&&activeRange){
  const anchor=computeAnchorFromRange(activeRange);
  if(!anchor)return;
  // Reuse existing annotation on the exact same anchor if present
  target=after.find(x=>!x.deleted&&x.anchor.blockIndex===anchor.blockIndex&&x.anchor.startOffset===anchor.startOffset&&x.anchor.exact===anchor.exact)||null;
  if(!target){
   target={id:uid(),anchor,style:{},note:'',createdAt:Date.now(),updatedAt:Date.now(),deleted:false};
   after.push(target);
  }
  activeAnnId=target.id;
 }
 if(!target)return;
 mutator(target);
 target.updatedAt=Date.now();
 if(!hasAnyStyle(target)){
  target.deleted=true;
  activeAnnId=null;
 }
 recordAction(label,before,after);
}

/* ---------- UI Construction: Floating Toolbar, Note Bubble, Drawer & Toast ---------- */
const toolbar=document.createElement('div');
toolbar.className='hkb-popover hkb-toolbar';
toolbar.setAttribute('role','toolbar');
toolbar.setAttribute('aria-label','文本标注工具栏');
toolbar.hidden=true;
toolbar.innerHTML=`
 <div class="hkb-tb-group">
  <button type="button" class="hkb-tb-btn" data-act="bold" title="加粗"><b>B</b></button>
  <button type="button" class="hkb-tb-btn" data-act="italic" title="倾斜"><i>I</i></button>
  <button type="button" class="hkb-tb-btn" data-ul="solid" title="单下划线" aria-label="单下划线"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 4v7a6 6 0 0 0 12 0V4"/><path d="M4 20h16"/></svg></button>
  <button type="button" class="hkb-tb-btn" data-ul="double" title="双下划线" aria-label="双下划线"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3.5v6.5a5 5 0 0 0 10 0V3.5"/><path d="M4 17.5h16"/><path d="M4 21h16"/></svg></button>
  <button type="button" class="hkb-tb-btn" data-ul="wavy" title="波浪下划线" aria-label="波浪下划线"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3.5v6.5a5 5 0 0 0 10 0V3.5"/><path d="M3.5 19.5q2.1-2.5 4.25 0t4.25 0 4.25 0 4.25 0"/></svg></button>
 </div>
 <span class="hkb-tb-sep"></span>
 <div class="hkb-tb-group">
  ${HL_COLORS.map(c=>`<button type="button" class="hkb-dot hkb-dot-hl-${c.id}" data-hl="${c.id}" title="${c.label}" aria-label="${c.label}"></button>`).join('')}
 </div>
 <span class="hkb-tb-sep"></span>
 <div class="hkb-tb-group">
  ${TEXT_COLORS.map(c=>`<button type="button" class="hkb-dot hkb-dot-tx-${c.id}" data-color="${c.id}" title="${c.label}" aria-label="${c.label}">A</button>`).join('')}
 </div>
 <span class="hkb-tb-sep"></span>
 <div class="hkb-tb-group">
  <button type="button" class="hkb-tb-btn" data-act="note" title="添加/编辑批注">✎</button>
  <button type="button" class="hkb-tb-btn hkb-tb-clear" data-act="clear" title="清除标注">✕</button>
 </div>
`;
document.body.append(toolbar);

const noteBubble=document.createElement('div');
noteBubble.className='hkb-popover hkb-note-bubble';
noteBubble.hidden=true;
noteBubble.innerHTML=`
 <div class="hkb-note-head"><span>批注笔记</span><button type="button" class="hkb-note-close" aria-label="关闭">×</button></div>
 <textarea class="hkb-note-input" rows="3" placeholder="写下你的理解、疑问或补充笔记…"></textarea>
 <div class="hkb-note-foot">
  <button type="button" class="hkb-note-del">删除批注</button>
  <button type="button" class="hkb-note-save">保存</button>
 </div>
`;
document.body.append(noteBubble);

const drawer=document.createElement('aside');
drawer.className='hkb-drawer';
drawer.id='annotatorDrawer';
drawer.setAttribute('aria-label','阅读标注与云端同步');
drawer.hidden=true;
drawer.innerHTML=`
 <div class="hkb-drawer-head">
  <div class="hkb-drawer-title">阅读标注 &amp; 笔记</div>
  <button type="button" class="hkb-drawer-close" aria-label="关闭面板">×</button>
 </div>
 <div class="hkb-drawer-controls">
  <label class="hkb-toggle-label"><input type="checkbox" id="hkbEnableToggle"><span>启用划词编辑</span></label>
  <div class="hkb-undo-group">
   <button type="button" id="hkbUndoBtn" title="撤销 (⌘Z)">↶ 撤销</button>
   <button type="button" id="hkbRedoBtn" title="重做 (⌘⇧Z)">↷ 重做</button>
  </div>
 </div>
 <div class="hkb-drawer-tabs" role="tablist">
  <button type="button" class="hkb-tab active" data-tab="list">本页标注 <span id="hkbTabCount">0</span></button>
  <button type="button" class="hkb-tab" data-tab="sync">云端同步</button>
 </div>
 <div class="hkb-drawer-body">
  <div class="hkb-tab-pane" data-pane="list">
   <div id="hkbAnnList" class="hkb-ann-list"></div>
  </div>
  <div class="hkb-tab-pane" data-pane="sync" hidden>
   <div class="hkb-sync-card">
    <div class="hkb-sync-status" id="hkbSyncStatus">状态：本地已保存（未配置云端 Token）</div>
    <label class="hkb-field"><span>GitHub Personal Access Token（仅需 <code>gist</code> 权限）</span><input id="hkbGistToken" type="password" autocomplete="off" placeholder="ghp_... 或 github_pat_..."></label>
    <label class="hkb-field"><span>私有 Gist ID（留空则首次同步自动创建；多端同步填入同一 ID）</span><input id="hkbGistId" type="text" autocomplete="off" placeholder="自动生成或粘贴已有 Gist ID"></label>
    <label class="hkb-toggle-label hkb-auto-sync"><input type="checkbox" id="hkbAutoSync"><span>编辑后自动同步至云端</span></label>
    <div class="hkb-sync-actions">
     <button type="button" id="hkbSaveSyncBtn" class="hkb-btn-primary">保存并立即同步</button>
     <button type="button" id="hkbPullSyncBtn">从云端拉取</button>
    </div>
   </div>
   <div class="hkb-sync-card">
    <div class="hkb-sync-sub">本地备份与迁移</div>
    <div class="hkb-sync-actions">
     <button type="button" id="hkbExportBtn">导出 JSON</button>
     <button type="button" id="hkbImportBtn">导入 JSON</button>
     <input type="file" id="hkbImportFile" accept="application/json" hidden>
    </div>
   </div>
   <div class="hkb-sync-card">
    <div class="hkb-sync-sub">最近操作记录</div>
    <div id="hkbHistoryList" class="hkb-history-list"></div>
   </div>
  </div>
 </div>
`;
document.body.append(drawer);

const toast=document.createElement('div');
toast.className='hkb-toast';
toast.setAttribute('aria-live','polite');
document.body.append(toast);
let toastTimer=0;
function showToast(msg){
 toast.textContent=msg;
 toast.classList.add('show');
 clearTimeout(toastTimer);
 toastTimer=setTimeout(()=>toast.classList.remove('show'),2000);
}

/* ---------- Toolbar Button in Header ---------- */
const headerBtn=document.getElementById('annotatorToggle');
const syncBtn=document.getElementById('cloudSyncToggle');
function updateBadge(){
 if(!headerBtn)return;
 const n=getPageEntries(false).length;
 let badge=headerBtn.querySelector('.hkb-badge');
 if(n>0){
  if(!badge){badge=document.createElement('span');badge.className='hkb-badge';headerBtn.append(badge)}
  badge.textContent=String(n);
 }else if(badge){badge.remove()}
 const tabCount=document.getElementById('hkbTabCount');
 if(tabCount)tabCount.textContent=String(n);
}
function updateUndoRedoButtons(){
 const u=document.getElementById('hkbUndoBtn'),r=document.getElementById('hkbRedoBtn');
 if(u)u.disabled=!undoStack.length;
 if(r)r.disabled=!redoStack.length;
}
function switchDrawerTab(tabName){
 drawer.querySelectorAll('.hkb-tab').forEach(t=>t.classList.toggle('active',t.dataset.tab===tabName));
 drawer.querySelectorAll('.hkb-tab-pane').forEach(p=>{p.hidden=p.dataset.pane!==tabName});
 if(tabName==='sync')renderHistory();
}
function openDrawer(show,tabName){
 if(show){
  drawer.classList.remove('closing');
  drawer.hidden=false;
  if(tabName)switchDrawerTab(tabName);
  syncInputsFromCfg();
  renderDrawerList();
  renderHistory();
  updateSyncStatusUI();
 }else if(!drawer.hidden){
  drawer.classList.add('closing');
 }
 if(headerBtn)headerBtn.setAttribute('aria-expanded',String(show));
}
drawer.addEventListener('animationend',e=>{
 if(e.target===drawer&&drawer.classList.contains('closing')){drawer.hidden=true;drawer.classList.remove('closing')}
});
if(headerBtn)headerBtn.onclick=()=>openDrawer(drawer.hidden||drawer.classList.contains('closing'));
if(syncBtn)syncBtn.onclick=()=>{
 if(!syncCfg.token||syncStatus==='error'){openDrawer(true,'sync');return}
 if(syncStatus==='syncing')return;
 syncWithGist({silent:false});
};
drawer.querySelector('.hkb-drawer-close').onclick=()=>openDrawer(false);

/* ---------- Positioning & Showing Floating Toolbar ---------- */
function positionPopover(el,rect){
 el.hidden=false;
 const ew=el.offsetWidth||280,eh=el.offsetHeight||44;
 let left=rect.left+rect.width/2-ew/2;
 left=Math.max(12,Math.min(innerWidth-ew-12,left));
 let top=rect.top-eh-10;
 if(top<80)top=rect.bottom+10;
 el.style.left=`${Math.round(left)}px`;
 el.style.top=`${Math.round(top)}px`;
}
function syncToolbarActiveState(){
 const entry=activeAnnId?findEntry(activeAnnId):null;
 const st=entry&&!entry.deleted?entry.style:{};
 const ul=normalizeUnderline(st.underline);
 toolbar.querySelector('[data-act="bold"]').classList.toggle('active',!!st.bold);
 toolbar.querySelector('[data-act="italic"]').classList.toggle('active',!!st.italic);
 toolbar.querySelectorAll('[data-ul]').forEach(b=>b.classList.toggle('active',ul===b.dataset.ul));
 toolbar.querySelector('[data-act="note"]').classList.toggle('active',!!(entry?.note&&entry.note.trim()));
 toolbar.querySelectorAll('[data-hl]').forEach(b=>b.classList.toggle('active',st.hl===b.dataset.hl));
 toolbar.querySelectorAll('[data-color]').forEach(b=>b.classList.toggle('active',st.color===b.dataset.color));
}
function hidePopovers(){
 toolbar.hidden=true;
 noteBubble.hidden=true;
}
function showToolbarForRect(rect){
 noteBubble.hidden=true;
 syncToolbarActiveState();
 positionPopover(toolbar,rect);
}

/* ---------- Selection & Click Listeners ---------- */
function handleSelection(){
 if(!enabled)return;
 const sel=window.getSelection();
 if(!sel||sel.isCollapsed||!sel.rangeCount){return}
 const range=sel.getRangeAt(0);
 if(!range.toString().trim())return;
 const anchor=computeAnchorFromRange(range);
 if(!anchor)return;
 activeRange=range.cloneRange();
 // Check if selection sits inside an existing annotation
 const startParent=range.startContainer.nodeType===Node.TEXT_NODE?range.startContainer.parentElement:range.startContainer;
 const existingSpan=startParent?.closest?.('span.hkb-ann');
 activeAnnId=existingSpan?existingSpan.dataset.annId:null;
 const rect=range.getBoundingClientRect();
 if(rect.width>0||rect.height>0)showToolbarForRect(rect);
}
article.addEventListener('mouseup',()=>setTimeout(handleSelection,10));
article.addEventListener('touchend',()=>setTimeout(handleSelection,40));

article.addEventListener('click',e=>{
 const span=e.target.closest?.('span.hkb-ann');
 if(!span)return;
 const sel=window.getSelection();
 if(sel&&!sel.isCollapsed)return;
 activeAnnId=span.dataset.annId;
 activeRange=null;
 const entry=findEntry(activeAnnId);
 if(!entry)return;
 const rect=span.getBoundingClientRect();
 if(entry.note&&entry.note.trim()&&!enabled){
  openNoteBubble(entry,rect);
 }else if(enabled){
  showToolbarForRect(rect);
 }
});

document.addEventListener('mousedown',e=>{
 if(toolbar.contains(e.target)||noteBubble.contains(e.target))return;
 if(e.target.closest?.('span.hkb-ann'))return;
 hidePopovers();
});

/* ---------- Toolbar Actions ---------- */
toolbar.addEventListener('mousedown',e=>e.preventDefault());
toolbar.addEventListener('click',e=>{
 const btn=e.target.closest('button');
 if(!btn)return;
 if(btn.dataset.act==='bold'){
  applyMutation(t=>{t.style.bold=!t.style.bold},'切换加粗');
 }else if(btn.dataset.act==='italic'){
  applyMutation(t=>{t.style.italic=!t.style.italic},'切换倾斜');
 }else if(btn.dataset.ul){
  const ul=btn.dataset.ul;
  applyMutation(t=>{t.style.underline=normalizeUnderline(t.style.underline)===ul?'':ul},UL_LABELS[ul]||'切换下划线');
 }else if(btn.dataset.hl){
  const col=btn.dataset.hl;
  applyMutation(t=>{t.style.hl=t.style.hl===col?'':col},'荧光涂抹');
 }else if(btn.dataset.color){
  const col=btn.dataset.color;
  applyMutation(t=>{t.style.color=t.style.color===col?'':col},'更改字体颜色');
 }else if(btn.dataset.act==='clear'){
  applyMutation(t=>{t.style={};t.note=''},'清除标注');
  hidePopovers();
  window.getSelection()?.removeAllRanges();
  return;
 }else if(btn.dataset.act==='note'){
  // Ensure entry exists before opening note bubble
  if(!activeAnnId&&activeRange){
   applyMutation(t=>{if(!t.style.hl&&!normalizeUnderline(t.style.underline))t.style.underline='solid'},'添加批注');
  }
  const entry=activeAnnId?findEntry(activeAnnId):null;
  if(entry){
   const rect=toolbar.getBoundingClientRect();
   openNoteBubble(entry,rect);
  }
  return;
 }
 syncToolbarActiveState();
 window.getSelection()?.removeAllRanges();
});

/* ---------- Note Bubble ---------- */
const noteInput=noteBubble.querySelector('.hkb-note-input');
function openNoteBubble(entry,rect){
 toolbar.hidden=true;
 activeAnnId=entry.id;
 noteInput.value=entry.note||'';
 positionPopover(noteBubble,rect);
 noteInput.focus();
}
noteBubble.querySelector('.hkb-note-close').onclick=()=>{noteBubble.hidden=true};
noteBubble.querySelector('.hkb-note-save').onclick=()=>{
 const val=noteInput.value.trim();
 applyMutation(t=>{t.note=val},val?'保存批注':'清空批注');
 noteBubble.hidden=true;
 showToast('批注已保存');
};
noteBubble.querySelector('.hkb-note-del').onclick=()=>{
 applyMutation(t=>{t.note=''},'删除批注');
 noteBubble.hidden=true;
 showToast('已删除批注');
};

/* ---------- Drawer Interactions ---------- */
const enableToggle=document.getElementById('hkbEnableToggle');
enableToggle.checked=enabled;
enableToggle.onchange=()=>{
 enabled=enableToggle.checked;
 try{localStorage.setItem(ENABLE_KEY,String(enabled))}catch(e){}
 if(!enabled)hidePopovers();
 showToast(enabled?'已开启划词标注':'已关闭划词标注（纯净阅读）');
};
document.getElementById('hkbUndoBtn').onclick=undo;
document.getElementById('hkbRedoBtn').onclick=redo;

drawer.querySelectorAll('.hkb-tab').forEach(tab=>{
 tab.onclick=()=>switchDrawerTab(tab.dataset.tab);
});

function renderDrawerList(){
 const host=document.getElementById('hkbAnnList');
 if(!host)return;
 const items=getPageEntries(false).slice().sort((a,b)=>(b.updatedAt||0)-(a.updatedAt||0));
 if(!items.length){
  host.innerHTML='<div class="hkb-empty">本页暂无标注。<br>在正文中选中任意文字即可进行加粗、倾斜、下划线、荧光涂抹、改色或添加批注。</div>';
  return;
 }
 host.innerHTML=items.map(item=>{
  const tags=[];
  if(item.style.bold)tags.push('加粗');
  if(item.style.italic)tags.push('倾斜');
  const ul=normalizeUnderline(item.style.underline);
  if(ul)tags.push(UL_LABELS[ul]);
  if(item.style.hl)tags.push('荧光');
  if(item.style.color)tags.push('变色');
  return `<div class="hkb-ann-card" data-id="${esc(item.id)}">
   <div class="hkb-ann-quote" data-hl="${esc(item.style.hl||'')}" data-color="${esc(item.style.color||'')}">${esc(item.anchor.exact.slice(0,120))}${item.anchor.exact.length>120?'…':''}</div>
   ${item.note?`<div class="hkb-ann-note">${esc(item.note)}</div>`:''}
   <div class="hkb-ann-meta">
    <span>${tags.join(' · ')||'标注'}</span>
    <span class="hkb-ann-ops">
     <button type="button" data-op="jump">定位</button>
     <button type="button" data-op="edit">批注</button>
     <button type="button" data-op="del">删除</button>
    </span>
   </div>
  </div>`;
 }).join('');
}

document.getElementById('hkbAnnList').addEventListener('click',e=>{
 const card=e.target.closest('.hkb-ann-card');
 if(!card)return;
 const id=card.dataset.id;
 const op=e.target.closest('button')?.dataset.op||'jump';
 if(op==='jump'){
  const span=article.querySelector(`span.hkb-ann[data-ann-id="${CSS.escape(id)}"]`);
  if(span){
   span.scrollIntoView({behavior:'smooth',block:'center'});
   span.classList.remove('hkb-pulse');
   void span.offsetWidth;
   span.classList.add('hkb-pulse');
  }
 }else if(op==='edit'){
  const entry=findEntry(id);
  const span=article.querySelector(`span.hkb-ann[data-ann-id="${CSS.escape(id)}"]`);
  if(entry){
   if(span)span.scrollIntoView({behavior:'smooth',block:'center'});
   openNoteBubble(entry,span?span.getBoundingClientRect():{left:innerWidth/2,top:140,width:0,height:0,bottom:140});
  }
 }else if(op==='del'){
  activeAnnId=id;activeRange=null;
  applyMutation(t=>{t.style={};t.note=''},'删除标注');
  showToast('已删除标注');
 }
});

function renderHistory(){
 const host=document.getElementById('hkbHistoryList');
 if(!host)return;
 const items=(store.history||[]).slice(0,25);
 if(!items.length){host.innerHTML='<div class="hkb-empty-sm">暂无操作记录</div>';return}
 host.innerHTML=items.map(h=>{
  const d=new Date(h.ts);
  const time=`${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`;
  return `<div class="hkb-hist-row"><span>${esc(h.label)}</span><small>${esc(time)}</small></div>`;
 }).join('');
}

/* ---------- Keyboard Shortcuts: Undo / Redo ---------- */
document.addEventListener('keydown',e=>{
 const tag=document.activeElement?.tagName;
 if(tag==='INPUT'||tag==='TEXTAREA'||tag==='SELECT')return;
 if((e.metaKey||e.ctrlKey)&&!e.altKey){
  const k=e.key.toLowerCase();
  if(k==='z'&&!e.shiftKey){if(undoStack.length){e.preventDefault();undo()}}
  else if((k==='z'&&e.shiftKey)||k==='y'){if(redoStack.length){e.preventDefault();redo()}}
 }else if(e.key==='Escape'){
  hidePopovers();
  if(!drawer.hidden)openDrawer(false);
 }
});

/* ---------- Private GitHub Gist Cloud Sync (Local-First + LWW Merge) ---------- */
function syncInputsFromCfg(){
 const tk=document.getElementById('hkbGistToken');
 const gi=document.getElementById('hkbGistId');
 const au=document.getElementById('hkbAutoSync');
 if(tk)tk.value=syncCfg.token||'';
 if(gi)gi.value=syncCfg.gistId||'';
 if(au)au.checked=syncCfg.autoSync!==false;
}
function updateSyncStatusUI(detail=''){
 const el=document.getElementById('hkbSyncStatus');
 let state='local',text='状态：本地已保存（未配置云端 Token）',tip='云端同步：未配置（点击设置）';
 if(syncCfg.token){
  if(syncStatus==='syncing'){
   state='syncing';text='状态：正在与 GitHub Gist 同步…';tip='云端同步：正在同步…';
  }else if(syncStatus==='pending'){
   state='pending';text='状态：有未同步更改，即将自动上传…';tip='云端同步：待上传（点击立即同步）';
  }else if(syncStatus==='error'){
   state='error';text='状态：同步失败'+(detail?`（${detail}）`:'');tip=`云端同步失败${detail?`：${detail}`:''}（点击查看设置）`;
  }else if(syncCfg.lastSync||syncStatus==='synced'){
   const ts=syncCfg.lastSync?new Date(syncCfg.lastSync).toLocaleTimeString():'刚刚';
   state='synced';text=`状态：已同步至私有 Gist（${ts}）`;tip=`云端已同步 · ${ts}（点击立即同步）`;
  }else{
   state='pending';text='状态：已配置 Token，待首次同步';tip='云端同步：点击立即同步';
  }
 }
 if(el){el.textContent=text;el.dataset.sync=state}
 if(syncBtn){syncBtn.dataset.sync=state;syncBtn.title=tip;syncBtn.setAttribute('aria-label',tip)}
}

function mergeStores(localData,remoteData){
 const merged={version:1,updatedAt:Math.max(localData.updatedAt||0,remoteData.updatedAt||0),pages:{},history:[]};
 const allPages=new Set([...Object.keys(localData.pages||{}),...Object.keys(remoteData.pages||{})]);
 for(const page of allPages){
  const byId=new Map();
  for(const item of (remoteData.pages?.[page]||[]))byId.set(item.id,item);
  for(const item of (localData.pages?.[page]||[])){
   const prev=byId.get(item.id);
   if(!prev||(item.updatedAt||0)>=(prev.updatedAt||0))byId.set(item.id,item);
  }
  merged.pages[page]=[...byId.values()];
 }
 const histMap=new Map();
 for(const h of [...(localData.history||[]),...(remoteData.history||[])])histMap.set(h.id,h);
 merged.history=[...histMap.values()].sort((a,b)=>(b.ts||0)-(a.ts||0)).slice(0,120);
 return merged;
}

async function gistRequest(url,opts={}){
 const res=await fetch(url,{
  ...opts,
  headers:{
   'Accept':'application/vnd.github+json',
   'Authorization':`Bearer ${syncCfg.token}`,
   'Content-Type':'application/json',
   ...(opts.headers||{}),
  },
 });
 if(!res.ok)throw new Error(`HTTP ${res.status}`);
 return res.json();
}

async function syncWithGist({pullOnly=false,silent=false}={}){
 if(!syncCfg.token)return;
 syncStatus='syncing';updateSyncStatusUI();
 try{
  if(syncCfg.gistId){
   const gist=await gistRequest(`https://api.github.com/gists/${encodeURIComponent(syncCfg.gistId)}`);
   const fileObj=gist.files?.[GIST_FILE];
   if(fileObj&&fileObj.content){
    try{
     const remote=JSON.parse(fileObj.content);
     store=mergeStores(store,remote);
     saveStore();
     renderAllAnnotations();
    }catch(e){}
   }
   if(!pullOnly){
    await gistRequest(`https://api.github.com/gists/${encodeURIComponent(syncCfg.gistId)}`,{
     method:'PATCH',
     body:JSON.stringify({files:{[GIST_FILE]:{content:JSON.stringify(store,null,2)}}}),
    });
   }
  }else if(!pullOnly){
   const created=await gistRequest('https://api.github.com/gists',{
    method:'POST',
    body:JSON.stringify({
     description:'知栈个人知识库 - 阅读标注与笔记云端同步（私有）',
     public:false,
     files:{[GIST_FILE]:{content:JSON.stringify(store,null,2)}},
    }),
   });
   syncCfg.gistId=created.id;
  }
  syncCfg.lastSync=Date.now();
  saveSyncCfg();
  syncInputsFromCfg();
  syncStatus='synced';updateSyncStatusUI();
  renderHistory();
  if(!silent)showToast('云端同步成功');
 }catch(err){
  syncStatus='error';updateSyncStatusUI(err.message);
  if(!silent)showToast('云端同步失败：'+err.message);
 }
}

function scheduleAutoSync(){
 if(!syncCfg.token||syncCfg.autoSync===false)return;
 syncStatus='pending';updateSyncStatusUI();
 clearTimeout(syncTimer);
 syncTimer=setTimeout(()=>syncWithGist({silent:true}),2200);
}

document.getElementById('hkbSaveSyncBtn').onclick=()=>{
 syncCfg.token=document.getElementById('hkbGistToken').value.trim();
 syncCfg.gistId=document.getElementById('hkbGistId').value.trim();
 syncCfg.autoSync=document.getElementById('hkbAutoSync').checked;
 saveSyncCfg();
 if(!syncCfg.token){updateSyncStatusUI();showToast('已清除云端 Token');return}
 syncWithGist({silent:false});
};
document.getElementById('hkbPullSyncBtn').onclick=()=>{
 syncCfg.token=document.getElementById('hkbGistToken').value.trim();
 syncCfg.gistId=document.getElementById('hkbGistId').value.trim();
 saveSyncCfg();
 if(!syncCfg.token||!syncCfg.gistId){showToast('请先填写 Token 和 Gist ID');return}
 syncWithGist({pullOnly:true,silent:false});
};

/* ---------- Local JSON Export / Import ---------- */
document.getElementById('hkbExportBtn').onclick=()=>{
 const blob=new Blob([JSON.stringify(store,null,2)],{type:'application/json'});
 const a=document.createElement('a');
 a.href=URL.createObjectURL(blob);
 a.download=`hkb-annotations-${new Date().toISOString().slice(0,10)}.json`;
 a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),1000);
 showToast('已导出 JSON 备份');
};
const importFile=document.getElementById('hkbImportFile');
document.getElementById('hkbImportBtn').onclick=()=>importFile.click();
importFile.onchange=async()=>{
 const file=importFile.files?.[0];
 if(!file)return;
 try{
  const imported=JSON.parse(await file.text());
  if(!imported||!imported.pages)throw new Error('格式不正确');
  store=mergeStores(store,imported);
  saveStore();
  renderAllAnnotations();
  renderHistory();
  scheduleAutoSync();
  showToast('已合并导入标注数据');
 }catch(err){showToast('导入失败：'+err.message)}
 importFile.value='';
};

/* ---------- Init ---------- */
renderAllAnnotations();
updateSyncStatusUI();
if(syncCfg.token&&syncCfg.gistId&&syncCfg.autoSync!==false){
 syncWithGist({pullOnly:true,silent:true});
}
setInterval(()=>{
 if(document.visibilityState==='visible'&&syncCfg.token&&syncCfg.gistId&&syncCfg.autoSync!==false&&syncStatus!=='syncing'){
  syncWithGist({pullOnly:true,silent:true});
 }
},5*60*1000);
})();
