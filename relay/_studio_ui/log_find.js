// === KEEP_MOUSE_HIGHLIGHT_V1 ===
(function(){
  if (window.__keepMouseHighlightV1) return;
  window.__keepMouseHighlightV1 = true;
  window.__isMouseDownForSel = false;
  document.addEventListener("mousedown", function(e){
    if (e.button === 0) window.__isMouseDownForSel = true;
  }, true);
  document.addEventListener("mouseup", function(){
    window.__isMouseDownForSel = false;
  }, true);
})();
function _hasActiveUserSelection(){
  if (window.__isMouseDownForSel) return true;
  var sel = window.getSelection ? window.getSelection() : null;
  return !!(sel && !sel.isCollapsed && String(sel.toString() || "").trim().length > 0);
}
// === /KEEP_MOUSE_HIGHLIGHT_V1 ===

(function(){
if (window.__logFindLoaded) return;
window.__logFindLoaded = true;

var BAR_ID = "logSearchBar";
var INP_ID = "logSearchInput";
var CNT_ID = "logSearchCount";
var OV_ID = "logHighlightOverlay";
var side = "left";
var query = "";
var cur = 0;
var marks = [];

function setSide(e){
if (e && typeof e.clientX === "number"){
  side = e.clientX >= window.innerWidth * 0.5 ? "right" : "left";
}
}
document.addEventListener("mousemove", setSide, true);
document.addEventListener("mousedown", setSide, true);
document.addEventListener("pointermove", setSide, true);

function getLogCard(){
var els = Array.from(document.querySelectorAll("div,section"));
for (var i = 0; i < els.length; i++){
  var txt = els[i].innerText || "";
  if (txt.indexOf("运行与错误日志") !== -1 && txt.indexOf("清空日志") !== -1 && txt.indexOf("保存并检查") === -1){
    return els[i];
  }
}
return null;
}

function getLogBody(card){
if (!card) return null;
var kids = Array.from(card.children).filter(function(el){
  return el.id !== BAR_ID && el.id !== OV_ID && (el.innerText || "").indexOf("清空日志") === -1;
});
return kids[kids.length - 1] || card;
}

function escHtml(s){
return s.replace(/[&<>"']/g, function(ch){
  return {"&":"&amp;","<":"&c10;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch];
});
}

function escRe(s){
return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function getRawLog(body){
if (!body) return "";
return (body.innerText || body.textContent || "").replace(/^\s*运行与错误日志\s*清空日志\s*/);
}

function renderHighlight(shouldScroll){
if (!shouldScroll && _hasActiveUserSelection()) return;
var card = getLogCard();
var body = getLogBody(card);
var badge = document.getElementById(CNT_ID);
var ov = document.getElementById(OV_ID);
if (ov) ov.style.display = "none";

if (!body){
  marks = [];
  if (badge) badge.textContent = "0/0";
  return;
}

body.querySelectorAll(".tg-log-row-hl").forEach(function(r){
  r.classList.remove("tg-log-row-hl");
  r.style.background = "";
});
body.querySelectorAll("mark[data-m]").forEach(function(el){
  var p = el.parentNode;
  if (!p) return;
  p.replaceChild(document.createTextNode(el.textContent || ""), el);
  p.normalize();
});
marks = [];

if (!query){
  if (badge) badge.textContent = "0/0";
  return;
}

var re;
try {
  re = new RegExp(escRe(query), "gi");
} catch (_) {
  if (badge) badge.textContent = "0/0";
  return;
}

var walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT, {
  acceptNode: function(node){
    if (!node.nodeValue) return NodeFilter.FILTER_REJECT;
    var el = node.parentElement;
    if (!el) return NodeFilter.FILTER_REJECT;
    if (el.closest("input, textarea, button, select, mark")) return NodeFilter.FILTER_REJECT;
    var t = el.tagName;
    if (t === "SCRIPT" || t === "STYLE") return NodeFilter.FILTER_REJECT;
    return NodeFilter.FILTER_ACCEPT;
  }
});

var textNodes = [];
var n;
while ((n = walker.nextNode())) textNodes.push(n);

var total = 0;
textNodes.forEach(function(tn){
  var val = tn.nodeValue;
  re.lastIndex = 0;
  if (!re.test(val)) return;
  re.lastIndex = 0;

  var frag = document.createDocumentFragment();
  var last = 0, m;
  while ((m = re.exec(val)) !== null){
    if (m.index > last){
      frag.appendChild(document.createTextNode(val.slice(last, m.index)));
    }
    var mk = document.createElement("mark");
    mk.setAttribute("data-m", String(total));
    mk.textContent = m[0];
    mk.style.cssText = "background:#facc15;color:#090d16;font-weight:700;padding:0 2px;border-radius:2px;";
    frag.appendChild(mk);
    marks.push(mk);
    total++;
    last = m.index + m[0].length;
    if (m[0].length === 0){ re.lastIndex++; break; }
  }
  if (last < val.length){
    frag.appendChild(document.createTextNode(val.slice(last)));
  }

  var host = tn.parentElement;
  if (host && host !== body && host.childElementCount < 30){
    host.classList.add("tg-log-row-hl");
    host.style.background = "rgba(59, 130, 246, 0.22)";
  }
  tn.parentNode.replaceChild(frag, tn);
});

if (!marks.length){
  if (badge) badge.textContent = "0/0";
  return;
}

cur = ((cur % marks.length) + marks.length) % marks.length;
marks.forEach(function(el, i){
  el.style.background = (i === cur) ? "#f97316" : "#facc15";
});
if (badge) badge.textContent = (cur + 1) + "/" + marks.length;

if (shouldScroll && marks[cur]){
  marks[cur].scrollIntoView({ block: "nearest", behavior: "smooth" });
}
}

(function(){
  if (window.__tgLogObsBound) return;
  window.__tgLogObsBound = true;
  var timer = null;
  var obs = new MutationObserver(function(muts){
    if (!query) return;
    for (var i = 0; i < muts.length; i++){
      var tgt = muts[i].target;
      if (tgt && tgt.closest && tgt.closest("mark[data-m]")) return;
    }
    clearTimeout(timer);
    timer = setTimeout(function(){ renderHighlight(false); }, 120);
  });
  obs.observe(document.body, { childList: true, subtree: true, characterData: true });
})();

function copyMatches(btn){
var body = getLogBody(getLogCard());
var lines = getRawLog(body).split("\n").filter(function(x){ return x.trim(); });
var picked = query ? lines.filter(function(x){ return x.toLowerCase().indexOf(query.toLowerCase()) !== -1; }) : [];
var text = (picked.length ? picked : lines).join("\n").trim();
if (!text) return;

var ta = document.createElement("textarea");
ta.value = text;
ta.style.cssText = "position:fixed;left:-9999px;";
document.body.appendChild(ta);
ta.select();
try { document.execCommand("copy"); } catch(e){}
document.body.removeChild(ta);
if (navigator.clipboard && navigator.clipboard.writeText){
  navigator.clipboard.writeText(text).catch(function(){});
}
if (btn){
  var orig = btn.textContent;
  btn.textContent = "已复制";
  setTimeout(function(){ btn.textContent = orig; }, 1200);
}
}

function ensureBar(){
var card = getLogCard();
if (!card || document.getElementById(BAR_ID)) return;

var bar = document.createElement("div");
bar.id = BAR_ID;
bar.style.cssText = "display:none;align-items:center;gap:6px;margin:8px 0;padding:6px 8px;background:#0f172a;border:1px solid #475569;border-radius:6px;font-size:12px;color:#f8fafc;";

var inp = document.createElement("input");
inp.id = INP_ID;
inp.placeholder = "搜索日志并高亮...";
inp.style.cssText = "flex:1;min-width:110px;padding:4px 8px;background:#020617;color:#f8fafc;border:1px solid #475569;border-radius:4px;font-family:monospace;font-size:12px;";

var cnt = document.createElement("span");
cnt.id = CNT_ID;
cnt.textContent = "0/0";
cnt.style.cssText = "min-width:44px;text-align:center;color:#cbd5e1;font-family:monospace;";

var prev = document.createElement("button");
prev.type = "button";
prev.textContent = "↑";
prev.style.cssText = "padding:3px 7px;background:#1e293b;color:#f8fafc;border:1px solid #475569;border-radius:4px;cursor:pointer;";

var next = document.createElement("button");
next.type = "button";
next.textContent = "↓";
next.style.cssText = "padding:3px 7px;background:#1e293b;color:#f8fafc;border:1px solid #475569;border-radius:4px;cursor:pointer;";

var cp = document.createElement("button");
cp.type = "button";
cp.textContent = "复制";
cp.style.cssText = "padding:3px 7px;background:#0f766e;color:#fff;border:none;border-radius:4px;cursor:pointer;";

var close = document.createElement("button");
close.type = "button";
close.textContent = "✕";
close.style.cssText = "padding:3px 7px;background:#334155;color:#f8fafc;border:none;border-radius:4px;cursor:pointer;";

inp.addEventListener("focus", function(){ side = "right"; });
inp.addEventListener("input", function(){
  query = (inp.value || "").trim();
  cur = 0;
  renderHighlight(true);
});
inp.addEventListener("keydown", function(e){
  if (e.key === "Enter"){
    e.preventDefault();
    if (!marks.length) return;
    cur = (cur + (e.shiftKey ? -1 : 1) + marks.length) % marks.length;
    renderHighlight(true);
  } else if (e.key === "Escape"){
    e.preventDefault();
    bar.style.display = "none";
    query = "";
    renderHighlight(false);
  }
});
prev.addEventListener("click", function(){
  if (!marks.length) return;
  cur = (cur - 1 + marks.length) % marks.length;
  renderHighlight(true);
});
next.addEventListener("click", function(){
  if (!marks.length) return;
  cur = (cur + 1) % marks.length;
  renderHighlight(true);
});
cp.addEventListener("click", function(){ copyMatches(cp); });
close.addEventListener("click", function(){
  bar.style.display = "none";
  query = "";
  renderHighlight(false);
});

bar.append(inp, cnt, prev, next, cp, close);
if (card.children.length >= 2) card.insertBefore(bar, card.children[1]);
else card.appendChild(bar);
}

function focusLeftInput(){
var bar = document.getElementById(BAR_ID);
if (bar) bar.style.display = "none";
query = "";
renderHighlight(false);

var inputs = Array.from(document.querySelectorAll("input")).filter(function(el){
  if (el.id === INP_ID) return false;
  var r = el.getBoundingClientRect();
  return r.width > 0 && r.height > 0 && r.left < window.innerWidth * 0.5;
});
var target = inputs.find(function(el){
  return /search|搜索|find/i.test((el.placeholder || "") + (el.ariaLabel || ""));
});
if (target){
  target.focus();
  target.select();
  return true;
}
return false;
}

document.addEventListener("keydown", function(e){
if (!(e.key && e.key.toLowerCase() === "f" && (e.ctrlKey || e.metaKey))) return;
if (side === "right"){
  e.preventDefault();
  ensureBar();
  var bar = document.getElementById(BAR_ID);
  if (bar){
    bar.style.display = "flex";
    var inp = document.getElementById(INP_ID);
    if (inp){
      inp.value = "";
      query = "";
      cur = 0;
      renderHighlight(false);
      inp.focus();
    }
  }
} else {
  if (focusLeftInput()) e.preventDefault();
}
}, true);

setInterval(function(){
ensureBar();
if (query) renderHighlight(false);
}, 800);
window.addEventListener("scroll", function(){ if (query) renderHighlight(false); }, true);
window.addEventListener("resize", function(){ if (query) renderHighlight(false); });
})();


/* === CONSOLE_SINGLE_VIEW_LAYOUT === */
html, body, #root, .app, .main-container, .console-wrap {
    overflow: hidden !important;
    max-height: 100vh !important;
    height: 100vh !important;
}
::-webkit-scrollbar {
    width: 0px !important;
    height: 0px !important;
    display: none !important;
}
::-webkit-scrollbar-button,
::-webkit-scrollbar-track,
::-webkit-scrollbar-thumb {
    display: none !important;
}
/* 拉长代码注入、输入记录与日志区，刚好贴合底部电话号码登录栏 */
.split-panels, .workspace-grid, .terminal-grid, .console-grid {
    flex: 1 1 auto !important;
    min-height: 0 !important;
    height: calc(100vh - 150px) !important;
}
textarea, .log-box, .history-box, .input-history, .code-input-area {
    min-height: 180px !important;
    flex: 1 1 auto !important;
}
.bottom-bar, .auth-bar, .session-bar, .phone-bar, .footer-controls {
    margin-top: auto !important;
    flex-shrink: 0 !important;
}
/* 隐藏多余重复的“清空记录”按钮，只保留合并后的“一键清空” */
button[data-dup-clear="1"], .dup-clear-btn {
    display: none !important;
}
/* === /CONSOLE_SINGLE_VIEW_LAYOUT === */
