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
var card = getLogCard();
var body = getLogBody(card);
var badge = document.getElementById(CNT_ID);
var ov = document.getElementById(OV_ID);

if (!ov){
  ov = document.createElement("div");
  ov.id = OV_ID;
  ov.style.cssText = "position:fixed;pointer-events:none;z-index:25;overflow:hidden;white-space:pre-wrap;word-break:break-word;color:transparent;display:none;";
  document.body.appendChild(ov);
}

if (!body || !query){
  ov.style.display = "none";
  marks = [];
  if (badge) badge.textContent = "0/0";
  return;
}

var rect = body.getBoundingClientRect();
if (rect.width < 20 || rect.height < 20){
  ov.style.display = "none";
  if (badge) badge.textContent = "0/0";
  return;
}

var cs = getComputedStyle(body);
ov.style.left = rect.left + "px";
ov.style.top = rect.top + "px";
ov.style.width = rect.width + "px";
ov.style.height = rect.height + "px";
ov.style.fontFamily = cs.fontFamily;
ov.style.fontSize = cs.fontSize;
ov.style.lineHeight = cs.lineHeight;
ov.style.padding = cs.padding;
ov.style.boxSizing = "border-box";
ov.style.display = "block";

var raw = getRawLog(body);
var re = new RegExp(escRe(query), "gi");
var last = 0, m, html =  total = 0;

while ((m = re.exec(raw)) !== null){
  html += escHtml(raw.slice(last, m.index));
  var active = (total === cur);
  html += '<mark data-m="' + total + '" style="background:' + (active ? "#f97316" : "#facc15") + ';color:#090d16;font-weight:700;padding:0 2px;border-radius:2px;">' + escHtml(m[0]) + "</mark>";
  last = m.index + m[0].length;
  total++;
  if (m[0].length === 0) re.lastIndex++;
}
html += escHtml(raw.slice(last));
ov.innerHTML = html;
ov.scrollTop = body.scrollTop;
ov.scrollLeft = body.scrollLeft;

marks = Array.from(ov.querySelectorAll("mark[data-m]"));
if (!marks.length){
  if (badge) badge.textContent = "0/0";
  return;
}

cur = ((cur % marks.length) + marks.length) % marks.length;
marks.forEach(function(el, i){
  el.style.background = (i === cur) ? "#f97316" : "#facc15";
});
if (badge) badge.textContent = (cur + 1) + "/" + marks.length;

if (shouldScroll){
  var target = marks[cur];
  if (target){
    var bRect = body.getBoundingClientRect();
    var tRect = target.getBoundingClientRect();
    body.scrollTop += (tRect.top - bRect.top) - body.clientHeight * 0.35;
    ov.scrollTop = body.scrollTop;
  }
}
}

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
