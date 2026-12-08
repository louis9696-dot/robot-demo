let loadedOnce = false;
function setText(id, val){ const el = document.getElementById(id); if (el && val !== undefined) el.textContent = val; }
function setPh(id, val){ const el = document.getElementById(id); if (el && val !== undefined) el.placeholder = val; }
function applyTexts(m){
  if (!m) return;
  document.title = m.title || document.title;
  setText('lblBot', m.bot_label);
  setText('btnStart', m.start);
  setText('btnStop', m.stop);
  setText('btnRestart', m.restart);
  setPh('phone', m.phone_ph);
  setText('btnSend', m.send_code);
  setPh('code', m.code_ph);
  setPh('pwd', m.pwd_ph);
  setText('btnLogin', m.sign_in);
  setText('btnLogout', m.logout);
  setText('lblLang', m.lang_label);
  setText('btnReload', m.reload);
  setText('btnSave', m.save);
  setText('lblLogs', m.logs_title);
  setText('btnClear', m.clear_logs);
}
function noteErr(e){
  const lb = document.getElementById('logBox');
  if (lb) lb.textContent += '\n[UI] ' + (e && e.message ? e.message : String(e));
}
async function changeLang(){
  try {
    await window.pywebview.api.set_lang(document.getElementById('lang').value);
    await poll();
  } catch (e) { noteErr(e); }
}
async function callApi(fn, ...args){
  try {
    const res = await window.pywebview.api[fn](...args);
    const d = typeof res === 'string' ? JSON.parse(res) : res;
    if (d && d.alert) alert(d.alert);
    await poll();
    return d || {};
  } catch (e) { noteErr(e); return {}; }
}
async function runAct(fn){ await callApi(fn); }
async function loadF(){
  try {
    if (!window.pywebview || !window.pywebview.api) return;
    const n = document.getElementById('f').value;
    const res = await window.pywebview.api.load_file(n);
    const d = typeof res === 'string' ? JSON.parse(res) : res;
    if (d && d.ok) {
      document.getElementById('ed').value = d.content || '';
      loadedOnce = true;
    } else if (d && d.alert) {
      alert(d.alert);
    }
  } catch (e) { noteErr(e); }
}
async function saveF(){ await callApi('save_file', document.getElementById('f').value, document.getElementById('ed').value); }
async function sendCode(){ await callApi('send_code', document.getElementById('sess').value, document.getElementById('phone').value.trim()); }
async function signIn(){
  const d = await callApi('sign_in', document.getElementById('sess').value, document.getElementById('code').value.trim(), document.getElementById('pwd').value);
  if (d && d.clear) { document.getElementById('code').value = ''; document.getElementById('pwd').value = ''; }
}
async function logoutSess(){ await callApi('logout_session', document.getElementById('sess').value); }
async function clr(){ await callApi('clear_logs'); const lb = document.getElementById('logBox'); if (lb) lb.textContent = ''; }
async function poll(){
  try {
    if (!window.pywebview || !window.pywebview.api) return;
    if (!loadedOnce) await loadF();
    const s = document.getElementById('sess').value;
    const raw = await window.pywebview.api.get_state(s);
    const d = typeof raw === 'string' ? JSON.parse(raw) : raw;
    if (!d) return;
    if (d.lang) {
      const ls = document.getElementById('lang');
      if (ls && ls.value !== d.lang) ls.value = d.lang;
    }
    if (d.i18n) applyTexts(d.i18n);
    const m = d.i18n || {};
    const el = document.getElementById('st');
    if (el) {
      el.textContent = d.running ? (m.running || '\u8fd0\u884c\u4e2d') : (m.stopped || '\u5df2\u505c\u6b62');
      el.className = d.running ? 'run' : 'stop';
    }
    const tpl = d.session_exists ? (m.sess_exists || '{s}.session') : (m.sess_missing || '{s}.session');
    setText('acct', tpl.replace('{s}', s));
    const lb = document.getElementById('logBox');
    if (lb && Array.isArray(d.logs)) {
      const bot = lb.scrollHeight - lb.scrollTop - lb.clientHeight < 40;
      lb.textContent = d.logs.join('\n');
      if (bot) lb.scrollTop = lb.scrollHeight;
    }
  } catch (e) { noteErr(e); }
}
setInterval(poll, 1200);
window.addEventListener('pywebviewready', () => { poll(); });
document.addEventListener('DOMContentLoaded', () => { poll(); });

(function(){let c14=ms=[],ix=-1;const gT=()=>document.querySelector("textarea"),gB=()=>document.getElementById("findBar"),gI=()=>document.getElementById("findInput"),gC=()=>document.getElementById("findCount");function rb(q){const t=gT();ms=[];ix=-1;if(!t||!q){if(gC())gC().textContent="0/0";return;}const x=t.value.toLowerCase(),n=q.toLowerCase();let p=0;while((p=x.indexOf(n,p))!==-1){ms.push(p);p+=Math.max(1,n.length);}if(gC())gC().textContent=ms.length?("1/"+ms.length):"0/0";}function jp(s){const t=gT(),i=gI();if(!t||!i)return;const q=i.value;if(q!==c14){c14=q;rb(q);}if(!ms.length)return;ix=(ix+s+ms.length)%ms.length;const st=ms[ix],en=st+q.length;t.focus();t.setSelectionRange(st,en);const ln=t.value.slice(0,st).split("\n").length,tl=Math.max(1,t.value.split("\n").length);t.scrollTop=Math.max(0,(t.scrollHeight*(ln/tl))-t.clientHeight*0.4);if(gC())gC().textContent=(ix+1)+"/"+ms.length;}function op(){const b2=gB(),i=gI();if(!b2||!i)return;b2.style.display="flex";i.focus();i.select();}function cl(){const b2=gB(),t=gT();if(b2)b2.style.display="none";if(t)t.focus();}window.addEventListener("keydown",(e)=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==="f"){e.preventDefault();op();}else if(e.key==="Escape"&&gB()&&gB().style.display!=="none"){e.preventDefault();cl();}},true);window.addEventListener("DOMContentLoaded",()=>{const i=gI();if(i){i.addEventListener("__off_input__",()=>{c14=i.value;rb(c14);if(ms.length)jp(1);});i.addEventListener("keydown",(e)=>{if(e.key==="Enter"){e.preventDefault();jp(e.shiftKey?-1:1);}});}const pv=document.getElementById("findPrevBtn"),nx=document.getElementById("findNextBtn"),cs=document.getElementById("findCloseBtn");if(pv)pv.addEventListener("click",()=>jp(-1));if(nx)nx.addEventListener("click",()=>jp(1));if(cs)cs.addEventListener("click",cl);});})();

/* === FINAL_SEARCH_V13 === */
(function () {
  function getTa() { return document.querySelector("textarea"); }
  function getInp() { return document.getElementById("findInput"); }
  function getCnt() { return document.getElementById("findCount"); }
  function escHtml(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&c10;").replace(/>/g, "&gt;");
  }

  let matches = [];
  let activePos = 0;

  function ensureOverlay(ta) {
    if (!ta || !ta.parentElement) return null;
    const parent = ta.parentElement;
    if (getComputedStyle(parent).position === "static") {
      parent.style.position = "relative";
    }
    let layer = document.getElementById("v13FindLayer");
    if (!layer || !parent.contains(layer)) {
      if (layer && layer.parentElement) layer.parentElement.removeChild(layer);
      layer = document.createElement("div");
      layer.id = "v13FindLayer";
      layer.style.position = "absolute";
      layer.style.pointerEvents = "none";
      layer.style.overflow = "hidden";
      layer.style.whiteSpace = "pre-wrap";
      layer.style.wordBreak = "break-word";
      layer.style.overflowWrap = "break-word";
      layer.style.color = "transparent";
      layer.style.background = "transparent";
      parent.insertBefore(layer, ta);
    }

    const cs = getComputedStyle(ta);
    const baseZ = Number.isFinite(parseInt(cs.zIndex, 10)) ? parseInt(cs.zIndex, 10) : 1;
    layer.style.zIndex = String(baseZ);
    ta.style.position = "relative";
    ta.style.zIndex = String(baseZ + 1);
    ta.style.backgroundColor = "transparent";

    layer.style.top = ta.offsetTop + "px";
    layer.style.left = ta.offsetLeft + "px";
    layer.style.width = ta.clientWidth + "px";
    layer.style.height = ta.clientHeight + "px";
    layer.style.fontFamily = cs.fontFamily;
    layer.style.fontSize = cs.fontSize;
    layer.style.fontWeight = cs.fontWeight;
    layer.style.fontStyle = cs.fontStyle;
    layer.style.lineHeight = cs.lineHeight;
    layer.style.letterSpacing = cs.letterSpacing;
    layer.style.tabSize = cs.tabSize;
    layer.style.paddingTop = cs.paddingTop;
    layer.style.paddingRight = cs.paddingRight;
    layer.style.paddingBottom = cs.paddingBottom;
    layer.style.paddingLeft = cs.paddingLeft;
    layer.style.boxSizing = "border-box";
    return layer;
  }

  function paintLayer(ta, inp) {
    const layer = ensureOverlay(ta);
    if (!ta || !layer) return null;
    const q = inp ? inp.value : "";
    if (!q || !matches.length) {
      layer.style.display = "none";
      layer.innerHTML = "";
      return null;
    }
    const text = ta.value;
    const low = text.toLowerCase();
    const ndl = q.toLowerCase();
    let html = "";
    let cursor = 0;
    let idx = 0;
    let hitNo = 0;

    while ((idx = low.indexOf(ndl, idx)) !== -1) {
      html += escHtml(text.slice(cursor, idx));
      const isCurrent = (hitNo === activePos);
      const bg = isCurrent ? "#f59e0b" : "#38bdf8";
      const outline = isCurrent ? "2px solid #fef08a" : "none";
      const idAttr = isCurrent ? ' id="v13ActiveMark"' : "";
      html += `<mark${idAttr} style="background:${bg};color:#0f172a;outline:${outline};border-radius:2px;padding:0 1px;">${escHtml(text.slice(idx, idx + ndl.length))}</mark>`;
      cursor = idx + ndl.length;
      hitNo += 1;
      idx += Math.max(1, ndl.length);
    }
    html += escHtml(text.slice(cursor));
    layer.style.display = "block";
    layer.innerHTML = html;
    layer.scrollTop = ta.scrollTop;
    layer.scrollLeft = ta.scrollLeft;
    return layer;
  }

  function recomputeMatches(resetPos) {
    const ta = getTa();
    const inp = getInp();
    const cnt = getCnt();
    matches = [];
    if (!ta || !inp || !inp.value) {
      activePos = 0;
      if (cnt) cnt.textContent = "0/0";
      paintLayer(ta, inp);
      return;
    }
    const hay = ta.value.toLowerCase();
    const ndl = inp.value.toLowerCase();
    let i = 0;
    while ((i = hay.indexOf(ndl, i)) !== -1) {
      matches.push(i);
      i += Math.max(1, ndl.length);
    }
    if (!matches.length) {
      activePos = 0;
      if (cnt) cnt.textContent = "0/0";
      paintLayer(ta, inp);
      return;
    }
    if (resetPos || activePos >= matches.length) {
      activePos = 0;
    }
    if (cnt) cnt.textContent = (activePos + 1) + "/" + matches.length;
    paintLayer(ta, inp);
  }

  function scrollToMatch(targetIdx) {
    const ta = getTa();
    const inp = getInp();
    const cnt = getCnt();
    if (!ta || !inp || !inp.value || !matches.length) return;

    activePos = ((targetIdx % matches.length) + matches.length) % matches.length;
    if (cnt) cnt.textContent = (activePos + 1) + "/" + matches.length;

    const layer = paintLayer(ta, inp);
    if (!layer) return;

    requestAnimationFrame(function () {
      const mark = layer.querySelector("#v13ActiveMark");
      if (mark) {
        const taRect = ta.getBoundingClientRect();
        const markRect = mark.getBoundingClientRect();
        const desiredTop = ta.clientHeight * 0.25;
        const delta = (markRect.top - taRect.top) - desiredTop;
        ta.scrollTop = Math.max(0, ta.scrollTop + delta);
        layer.scrollTop = ta.scrollTop;
        layer.scrollLeft = ta.scrollLeft;
      }
      if (inp) inp.focus();
    });
  }

  function hookControls() {
    const ta = getTa();
    if (ta && !ta.dataset.v13) {
      ta.dataset.v13 = "1";
      ta.addEventListener("scroll", function () {
        const layer = document.getElementById("v13FindLayer");
        if (layer) {
          layer.scrollTop = ta.scrollTop;
          layer.scrollLeft = ta.scrollLeft;
        }
      });
      ta.addEventListener("__off_input__", function () {
        recomputeMatches(false);
      });
    }

    const inp = getInp();
    if (inp && !inp.dataset.v13) {
      inp.dataset.v13 = "1";
      inp.addEventListener("__off_input__", function (e) {
        if (e && e.isComposing) return;
        recomputeMatches(true);
      });
      inp.addEventListener("compositionend", function () {
        recomputeMatches(true);
      });
      inp.addEventListener("keydown", function (e) {
        if (e.isComposing) return;
        if (e.key === "Enter" || e.keyCode === 13) {
          e.preventDefault();
          e.stopImmediatePropagation();
          recomputeMatches(false);
          if (matches.length) {
            scrollToMatch(activePos + (e.shiftKey ? -1 : 1));
          }
        } else if (e.key === "Escape") {
          e.preventDefault();
          e.stopImmediatePropagation();
          const bar = document.getElementById("findBar");
          if (bar) bar.style.display = "none";
          const layer = document.getElementById("v13FindLayer");
          if (layer) layer.style.display = "none";
        }
      }, true);
    }

    const nb = document.getElementById("findNextBtn");
    if (nb && !nb.dataset.v13) {
      nb.dataset.v13 = "1";
      nb.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopImmediatePropagation();
        recomputeMatches(false);
        if (matches.length) scrollToMatch(activePos + 1);
      }, true);
    }

    const pb = document.getElementById("findPrevBtn");
    if (pb && !pb.dataset.v13) {
      pb.dataset.v13 = "1";
      pb.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopImmediatePropagation();
        recomputeMatches(false);
        if (matches.length) scrollToMatch(activePos - 1);
      }, true);
    }
  }

  document.addEventListener("DOMContentLoaded", hookControls);
  setInterval(hookControls, 500);
})();

/* === SEARCH_NO_JUMP_V15 === */
(function () {
function getTa() { return document.querySelector("textarea"); }
function getInp() { return document.getElementById("findInput"); }
function getCnt() { return document.getElementById("findCount"); }
function escHtml(s) {
return s.replace(/&/g, "&amp;").replace(/</g, "&c10;").replace(/>/g, "&gt;");
}

let matches = [];
let activePos = 0;

function ensureOverlay(ta) {
if (!ta || !ta.parentElement) return null;
const parent = ta.parentElement;
if (getComputedStyle(parent).position === "static") {
  parent.style.position = "relative";
}
let layer = document.getElementById("v15FindLayer");
if (!layer || !parent.contains(layer)) {
  if (layer && layer.parentElement) layer.parentElement.removeChild(layer);
  layer = document.createElement("div");
  layer.id = "v15FindLayer";
  layer.style.position = "absolute";
  layer.style.pointerEvents = "none";
  layer.style.overflow = "hidden";
  layer.style.whiteSpace = "pre-wrap";
  layer.style.wordBreak = "break-word";
  layer.style.overflowWrap = "break-word";
  layer.style.color = "transparent";
  layer.style.background = "transparent";
  parent.insertBefore(layer, ta);
}

const cs = getComputedStyle(ta);
const baseZ = Number.isFinite(parseInt(cs.zIndex, 10)) ? parseInt(cs.zIndex, 10) : 1;
layer.style.zIndex = String(baseZ);
ta.style.position = "relative";
ta.style.zIndex = String(baseZ + 1);
ta.style.backgroundColor = "transparent";

layer.style.top = ta.offsetTop + "px";
layer.style.left = ta.offsetLeft + "px";
layer.style.width = ta.clientWidth + "px";
layer.style.height = ta.clientHeight + "px";
layer.style.fontFamily = cs.fontFamily;
layer.style.fontSize = cs.fontSize;
layer.style.fontWeight = cs.fontWeight;
layer.style.fontStyle = cs.fontStyle;
layer.style.lineHeight = cs.lineHeight;
layer.style.letterSpacing = cs.letterSpacing;
layer.style.tabSize = cs.tabSize;
layer.style.paddingTop = cs.paddingTop;
layer.style.paddingRight = cs.paddingRight;
layer.style.paddingBottom = cs.paddingBottom;
layer.style.paddingLeft = cs.paddingLeft;
layer.style.boxSizing = "border-box";
return layer;
}

function paintLayer(ta, inp) {
const layer = ensureOverlay(ta);
if (!ta || !layer) return null;
const q = inp ? inp.value : "";
if (!q || !matches.length) {
  layer.style.display = "none";
  layer.innerHTML = "";
  return null;
}
const text = ta.value;
const low = text.toLowerCase();
const ndl = q.toLowerCase();
let html = "";
let cursor = 0;
let idx = 0;
let hitNo = 0;

while ((idx = low.indexOf(ndl, idx)) !== -1) {
  html += escHtml(text.slice(cursor, idx));
  const isCurrent = (hitNo === activePos);
  const bg = isCurrent ? "#f59e0b" : "#38bdf8";
  const outline = isCurrent ? "2px solid #fef08a" : "none";
  const idAttr = isCurrent ? ' id="v15ActiveMark"' : "";
  html += `<mark${idAttr} style="background:${bg};color:#0f172a;outline:${outline};border-radius:2px;padding:0 1px;">${escHtml(text.slice(idx, idx + ndl.length))}</mark>`;
  cursor = idx + ndl.length;
  hitNo += 1;
  idx += Math.max(1, ndl.length);
}
html += escHtml(text.slice(cursor));
layer.style.display = "block";
layer.innerHTML = html;
layer.scrollTop = ta.scrollTop;
layer.scrollLeft = ta.scrollLeft;
return layer;
}

// 输入时只算匹配和高亮，绝不改 textarea 滚动或焦点
function updateHighlightOnly() {
const ta = getTa();
const inp = getInp();
const cnt = getCnt();
matches = [];
if (!ta || !inp || !inp.value) {
  activePos = 0;
  if (cnt) cnt.textContent = "0/0";
  paintLayer(ta, inp);
  return;
}
const hay = ta.value.toLowerCase();
const ndl = inp.value.toLowerCase();
let i = 0;
while ((i = hay.indexOf(ndl, i)) !== -1) {
  matches.push(i);
  i += Math.max(1, ndl.length);
}
if (!matches.length) {
  activePos = 0;
  if (cnt) cnt.textContent = "0/0";
  paintLayer(ta, inp);
  return;
}
if (activePos >= matches.length) activePos = 0;
if (cnt) cnt.textContent = (activePos + 1) + "/" + matches.length;
paintLayer(ta, inp);
}

// 仅在按 Enter 或点上下按钮时才滚动到匹配处
function goMatch(step) {
const ta = getTa();
const inp = getInp();
const cnt = getCnt();
if (!ta || !inp || !inp.value) return;
if (!matches.length) updateHighlightOnly();
if (!matches.length) return;

activePos = ((activePos + step) % matches.length + matches.length) % matches.length;
if (cnt) cnt.textContent = (activePos + 1) + "/" + matches.length;

const layer = paintLayer(ta, inp);
if (!layer) return;

requestAnimationFrame(function () {
  const mark = layer.querySelector("#v15ActiveMark");
  if (mark) {
    const taRect = ta.getBoundingClientRect();
    const markRect = mark.getBoundingClientRect();
    const desiredTop = ta.clientHeight * 0.25;
    const delta = (markRect.top - taRect.top) - desiredTop;
    ta.scrollTop = Math.max(0, ta.scrollTop + delta);
    layer.scrollTop = ta.scrollTop;
    layer.scrollLeft = ta.scrollLeft;
  }
  if (inp) inp.focus();
});
}

function initOnce() {
const ta = getTa();
if (ta && !ta.dataset.v15) {
  ta.dataset.v15 = "1";
  ta.addEventListener("scroll", function () {
    const layer = document.getElementById("v15FindLayer");
    if (layer) {
      layer.scrollTop = ta.scrollTop;
      layer.scrollLeft = ta.scrollLeft;
    }
  });
  ta.addEventListener("input", function () {
    updateHighlightOnly();
  });
}

const inp = getInp();
if (inp && !inp.dataset.v15) {
  inp.dataset.v15 = "1";
  inp.addEventListener("input", function (e) {
    if (e && e.isComposing) return;
    activePos = 0;
    updateHighlightOnly();
  });
  inp.addEventListener("compositionend", function () {
    activePos = 0;
    updateHighlightOnly();
  });
  inp.addEventListener("keydown", function (e) {
    if (e.isComposing) return;
    if (e.key === "Enter" || e.keyCode === 13) {
      e.preventDefault();
      e.stopImmediatePropagation();
      goMatch(e.shiftKey ? -1 : 1);
    } else if (e.key === "Escape") {
      e.preventDefault();
      e.stopImmediatePropagation();
      const bar = document.getElementById("findBar");
      if (bar) bar.style.display = "none";
      const layer = document.getElementById("v15FindLayer");
      if (layer) layer.style.display = "none";
    }
  }, true);
}

const nb = document.getElementById("findNextBtn");
if (nb && !nb.dataset.v15) {
  nb.dataset.v15 = "1";
  nb.addEventListener("click", function (e) {
    e.preventDefault();
    e.stopImmediatePropagation();
    goMatch(1);
  }, true);
}

const pb = document.getElementById("findPrevBtn");
if (pb && !pb.dataset.v15) {
  pb.dataset.v15 = "1";
  pb.addEventListener("click", function (e) {
    e.preventDefault();
    e.stopImmediatePropagation();
    goMatch(-1);
  }, true);
}
}

document.addEventListener("DOMContentLoaded", initOnce);
setInterval(initOnce, 800);
})();
/* === RIGHT_LOG_FIND === */
(function(){if(document.getElementById("logFindScript"))return;var s=document.createElement("script");s.id="logFindScript";s.src="/log_find.js?v="+Date.now();document.body.appendChild(s);})();

// === LOG_MOUSE_SELECT_GUARD_V1 ===
(function(){
  if (window.__logMouseSelectGuard) return;
  window.__logMouseSelectGuard = true;
  var draggingLog = false;
  document.addEventListener("mousedown", function(e){
    if (e.target && e.target.closest && e.target.closest("#logBox")) draggingLog = true;
  }, true);
  document.addEventListener("mouseup", function(){
    draggingLog = false;
  }, true);

  function hasLogSelection(){
    var sel = window.getSelection ? window.getSelection() : null;
    if (!sel || sel.isCollapsed || !sel.toString()) return false;
    var lb = document.getElementById("logBox");
    if (!lb) return false;
    return (sel.anchorNode && lb.contains(sel.anchorNode)) || (sel.focusNode && lb.contains(sel.focusNode));
  }

  var origDesc = Object.getOwnPropertyDescriptor(Node.prototype, "textContent");
  if (origDesc && origDesc.set){
    Object.defineProperty(Node.prototype, "textContent", {
      get: origDesc.get,
      set: function(v){
        if (this && this.id === "logBox" && (draggingLog || hasLogSelection())){
          return;
        }
        return origDesc.set.call(this, v);
      },
      configurable: true
    });
  }
})();
// === /LOG_MOUSE_SELECT_GUARD_V1 ===
