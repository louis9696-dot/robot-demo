(function () {
if (window.__studioTermInjectV13) return;
window.__studioTermInjectV13 = true;

const style = document.createElement("style");
style.textContent = `
#studioTermPanel, #studioTermPanel *, #rightBox, #rightBox *, .log-content, .log-content *, pre, textarea {
  user-select: text !important;
  -webkit-user-select: text !important;
}
#studioTabBar {
  display: flex !important;
  visibility: visible !important;
  align-items: center;
  gap: 6px;
  padding: 6px 8px;
  background: #0f172a;
  border-bottom: 1px solid #334155;
  font-family: Menlo, Monaco, Consolas, monospace;
  font-size: 12px;
  position: relative;
  z-index: 9999;
}
.studio-tab-btn {
  padding: 4px 12px;
  border-radius: 5px;
  border: 1px solid #475569;
  background: #1e293b;
  color: #cbd5e1;
  cursor: pointer;
  font-size: 12px;
}
.studio-tab-btn.active {
  background: #2563eb;
  border-color: #3b82f6;
  color: #ffffff;
  font-weight: 600;
}
body.studio-mode-main [data-studio-code-editor="1"] {
  display: none !important;
}
body.studio-mode-editor [data-studio-main-workspace="1"] {
  display: none !important;
}
body.studio-mode-editor [data-studio-code-editor="1"] {
  display: block !important;
  visibility: visible !important;
  padding: 10px !important;
}
#studioMainWorkspace {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  padding: 8px;
  align-items: start;
  box-sizing: border-box;
}
#studioTermPanel {
  grid-column: 1;
  grid-row: 1;
  border: 1px solid #334155;
  border-radius: 8px;
  background: #0b1220;
  color: #e2e8f0;
  padding: 8px;
  font-family: Menlo, Monaco, Consolas, monospace;
  display: flex;
  flex-direction: column;
  min-height: 360px;
}
#studioRightLogColumn {
  grid-column: 2;
  grid-row: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}
#studioRightLogColumn > * {
  max-width: 100%;
  box-sizing: border-box;
}
.studio-log-find-inline {
  position: relative !important;
  float: none !important;
  top: auto !important;
  left: auto !important;
  right: auto !important;
  bottom: auto !important;
  transform: none !important;
  margin-bottom: 6px !important;
  max-width: 100% !important;
  box-sizing: border-box !important;
  flex-shrink: 0 !important;
}
#studioTermHeader {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
  gap: 6px;
  flex-wrap: wrap;
}
#studioTermActions {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.studio-btn {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 4px;
  border: 1px solid #475569;
  background: #1e293b;
  color: #f8fafc;
  cursor: pointer;
}
.studio-btn:hover { background: #334155; }
#studioTermStack {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
}
#studioLeftPane {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
#studioLeftBar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11px;
  color: #94a3b8;
}
#studioLeftBtns {
  display: flex;
  align-items: center;
  gap: 4px;
}
#studioCodeInput {
  width: 100%;
  min-height: 120px;
  max-height: 240px;
  background: #020617;
  color: #e2e8f0;
  border: 1px solid #334155;
  border-radius: 6px;
  padding: 8px;
  font-family: Menlo, Monaco, Consolas, monospace;
  font-size: 12px;
  resize: vertical;
  box-sizing: border-box;
}
#studioFindBar {
  display: none;
  align-items: center;
  gap: 6px;
  margin-bottom: 6px;
  padding: 4px 8px;
  background: #1e293b;
  border: 1px solid #475569;
  border-radius: 6px;
  font-size: 12px;
}
#studioFindInput {
  background: #020617;
  color: #f8fafc;
  border: 1px solid #475569;
  border-radius: 4px;
  padding: 2px 6px;
  font-size: 12px;
  width: 180px;
}
mark.studio-hl {
  background: #f59e0b;
  color: #090d16;
  border-radius: 2px;
  padding: 0 1px;
}
mark.studio-hl.active {
  background: #38bdf8;
  color: #ffffff;
}
`;
style.textContent += `
    html, body {
      max-width: 100vw !important;
      overflow-x: hidden !important;
      box-sizing: border-box !important;
    }
    #studioMainWorkspace {
      width: 100% !important;
      max-width: 100% !important;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) !important;
    }
    #studioTermPanel, #studioTermStack, #studioLeftPane, #studioLeftBar {
      min-width: 0 !important;
      max-width: 100% !important;
      box-sizing: border-box !important;
    }
    #studioCodeInput {
      width: 100% !important;
      max-width: 100% !important;
      min-height: 110px !important;
      max-height: 200px !important;
      overflow-y: auto !important;
      overflow-x: hidden !important;
      white-space: pre-wrap !important;
      word-break: break-all !important;
    }
    #termOutput {
      max-width: 100% !important;
      min-height: 130px !important;
      max-height: 260px !important;
      overflow: auto !important;
      white-space: pre-wrap !important;
      word-break: break-all !important;
    }
`;
  style.textContent+=`
#studioRightLogColumn{max-height:calc(100vh - 90px)!important;overflow-y:auto!important;}
#studioRightLogColumn pre,#studioRightLogColumn textarea,#studioRightLogColumn .log-content,#studioRightLogColumn [class*="log" i]{max-height:65vh!important;overflow-y:auto!important;}
`;
  style.textContent+=`
html, body {
  min-height: 100vh !important;
  height: auto !important;
  padding-bottom: 8px !important;
  margin-bottom: 0 !important;
}
#studioMainWorkspace {
  min-height: 0 !important;
  margin-bottom: 8px !important;
}
#studioRightLogColumn,
#studioRightLogColumn pre,
#studioRightLogColumn textarea,
#studioRightLogColumn .log-content,
#studioRightLogColumn [class*="log" i] {
  max-height: 44vh !important;
  overflow-y: auto !important;
}
`;
  style.textContent+=`
html, body, #root, #app, .main, .container, .page, main {
height: 100vh !important;
max-height: 100vh !important;
min-height: 0 !important;
margin: 0 !important;
padding-bottom: 0 !important;
overflow: hidden !important;
}
#studioMainWorkspace {
max-height: calc(100vh - 165px) !important;
min-height: 0 !important;
overflow: hidden !important;
}
#studioRightLogColumn,
#studioRightLogColumn pre,
#studioRightLogColumn textarea,
#studioRightLogColumn .log-content,
#studioRightLogColumn [class*="log" i] {
max-height: calc(100vh - 235px) !important;
overflow-y: auto !important;
}
`;
  style.textContent+=`
#studioEditorTabPane, #studioCodeEditorWrap, #studioEditorPanel, [id*="editor" i][id*="pane" i], [id*="editor" i][id*="wrap" i], .monaco-editor, .CodeMirror {
min-height: calc(100vh - 185px) !important;
height: calc(100vh - 185px) !important;
max-height: calc(100vh - 185px) !important;
overflow: auto !important;
}
#studioEditorTabPane textarea, [id*="editor" i] textarea {
width: 100% !important;
min-height: calc(100vh - 220px) !important;
height: calc(100vh - 220px) !important;
overflow: auto !important;
}
`;
  document.head.appendChild(style);

function selectAnyElement(el) {
if (!el) return false;
if (el.tagName === "TEXTAREA" || el.tagName === "INPUT") {
  el.focus();
  el.select();
  return true;
}
const sel = window.getSelection();
if (!sel) return false;
try {
  const range = document.createRange();
  range.selectNodeContents(el);
  sel.removeAllRanges();
  sel.addRange(range);
  if (el.focus) {
    if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "-1");
    el.focus({ preventScroll: true });
  }
  return sel.toString().length > 0;
} catch (_) {
  return false;
}
}

function findCodeEditorCard() {
const saveBtn = Array.from(document.querySelectorAll("button")).find(
  (b) => (b.textContent || "").trim() === "保存并检查"
);
const reloadBtn = Array.from(document.querySelectorAll("button")).find(
  (b) => (b.textContent || "").trim() === "重新载入"
);
const seed = saveBtn || reloadBtn;
if (!seed) return null;
let cur = seed.parentElement;
while (cur && cur.parentElement && cur.parentElement !== document.body) {
  if (cur.id === "studioMainWorkspace" || cur.id === "studioRightLogColumn") break;
  const r = cur.getBoundingClientRect();
  if (r.width > 320 && r.height > 220) return cur;
  cur = cur.parentElement;
}
return seed.parentElement;
}

function findPrimaryLogCard() {
const clearLogBtns = Array.from(document.querySelectorAll("button")).filter(
  (b) => (b.textContent || "").trim() === "清空日志"
);
for (const btn of clearLogBtns) {
  let cur = btn.parentElement;
  while (cur && cur.parentElement && cur.parentElement !== document.body) {
    if (cur.id === "studioRightLogColumn" || cur.id === "studioMainWorkspace") break;
    const r = cur.getBoundingClientRect();
    if (r.width > 320 && r.height > 150) return cur;
    cur = cur.parentElement;
  }
}
return null;
}

function keepLogCardInRightColumn() {
const primaryCard = findPrimaryLogCard();
if (!primaryCard || primaryCard.id === "studioRightLogColumn" || primaryCard.id === "studioMainWorkspace") return;
if (primaryCard.parentElement !== rightLogCol) {
  rightLogCol.appendChild(primaryCard);
}
}

function dockLogSearchBarInsideCard() {
const primaryCard = findPrimaryLogCard() || rightLogCol;
const inp = Array.from(document.querySelectorAll("input")).find((el) =>
  (el.placeholder || "").includes("搜索日志")
);
if (!inp) return;
let bar = inp.parentElement;
for (let i = 0; i < 4 && bar && bar.parentElement; i++) {
  if (bar.id === "studioRightLogColumn" || bar.id === "studioMainWorkspace") break;
  const cs = getComputedStyle(bar);
  if (cs.position === "fixed" || cs.position === "absolute" || bar.getBoundingClientRect().height < 75) {
    bar.classList.add("studio-log-find-inline");
    if (primaryCard && !primaryCard.contains(bar)) {
      primaryCard.insertBefore(bar, primaryCard.firstChild);
    }
    break;
  }
  bar = bar.parentElement;
}
}

function findTopLogTarget(btnEl) {
let container = btnEl ? btnEl.parentElement : null;
for (let i = 0; i < 4 && container && container.parentElement; i++) {
  container = container.parentElement;
  const candidates = Array.from(container.querySelectorAll("textarea, pre, code, div, span"))
    .filter((node) => {
      if (
        node.id === "studioSelectTopLogBtn" ||
        (node.textContent || "").trim() === "清空日志" ||
        (node.textContent || "").trim() === "运行与错误日志"
      ) {
        return false;
      }
      if (node.closest && node.closest("#studioTermPanel")) return false;
      const r = node.getBoundingClientRect();
      const txt = (node.value !== undefined && node.tagName === "TEXTAREA" ? node.value : node.textContent) || "";
      return r.width > 120 && r.height > 80 && txt.trim().length > 0;
    });
  candidates.sort((a, b) => a.querySelectorAll("*").length - b.querySelectorAll("*").length);
  if (candidates.length) return candidates[0];
}
return document.getElementById("rightBox") || document.querySelector(".log-content, [class*='log' i], [id*='log' i]");
}

function injectTopLogSelectBtn() {
if (document.getElementById("studioSelectTopLogBtn")) return;
const clearBtn = Array.from(document.querySelectorAll("button")).find(
  (b) => (b.textContent || "").trim() === "清空日志"
);
const btn = document.createElement("button");
btn.id = "studioSelectTopLogBtn";
btn.type = "button";
btn.className = "studio-btn";
btn.textContent = "全选";
btn.style.marginRight = "6px";
btn.onclick = (ev) => {
  ev.preventDefault();
  ev.stopPropagation();
  const target = findTopLogTarget(btn);
  selectAnyElement(target);
};
if (clearBtn && clearBtn.parentElement) {
  clearBtn.parentElement.insertBefore(btn, clearBtn);
}
}

const tabBar = document.createElement("div");
tabBar.id = "studioTabBar";
tabBar.innerHTML = `
<button id="studioTabMain" class="studio-tab-btn active" type="button">代码注入与日志</button>
<button id="studioTabEditor" class="studio-tab-btn" type="button">代码编辑器（独立 Tab）</button>
`;

const workspace = document.createElement("div");
workspace.id = "studioMainWorkspace";
workspace.setAttribute("data-studio-main-workspace", "1");

const rightLogCol = document.createElement("div");
rightLogCol.id = "studioRightLogColumn";

const panel = document.createElement("div");
panel.id = "studioTermPanel";
panel.setAttribute("data-zone", "top-left");
panel.innerHTML = `
<div id="studioTermHeader">
  <span style="font-weight:600;color:#e2e8f0;">代码注入与问题终端</span>
  <div id="studioTermActions">
    <button id="studioRunBtn" class="studio-btn" type="button">直接查/运行 (Enter)</button>
    <button id="studioSelectOutputBtn" class="studio-btn" type="button" style="display:none;">全选</button>
    <button id="studioClearLogsBtn" class="studio-btn" type="button" style="display:none;">一键清空</button>
    <button id="studioFindToggle" class="studio-btn" type="button">查找 (Ctrl/Cmd+F)</button>
  </div>
</div>
<div id="studioFindBar">
  <input id="studioFindInput" type="text" placeholder="搜索当前区域关键词..." />
  <span id="studioFindCount">0/0</span>
  <button id="studioFindPrev" class="studio-btn" type="button">↑</button>
  <button id="studioFindNext" class="studio-btn" type="button">↓</button>
  <button id="studioFindClose" class="studio-btn" type="button">✕</button>
</div>
<div id="studioTermStack">
  <div id="studioLeftPane">
    <div id="studioLeftBar">
      <span>命令 / 代码输入区</span>
      <div id="studioLeftBtns">
        <button id="studioSelectInputBtn" class="studio-btn" type="button">全选</button>
        <button id="studioClearInputBtn" class="studio-btn" type="button">一键清空</button>
      </div>
    </div>
    <textarea id="studioCodeInput" placeholder="输入命令或代码（Enter 直接查/运行，Shift+Enter 换行）..."></textarea>
  </div>
  <div id="studioOutputBar" style="display:flex;align-items:center;justify-content:space-between;font-size:11px;color:#94a3b8;margin-bottom:4px;"><span>输出 / 记录显示区</span><div style="display:flex;gap:4px;"><button id="studioSelectInputBtn" class="studio-btn" type="button">全选</button><button id="studioClearInputBtn" class="studio-btn" type="button">一键清空</button></div></div><pre id="termOutput" style="min-height:140px;max-height:280px;margin:0;background:#020617;color:#93c5fd;border:1px solid #334155;border-radius:6px;padding:8px;font-family:Menlo,Monaco,Consolas,monospace;font-size:12px;overflow:auto;white-space:pre-wrap;flex:1;">[终端就绪] 可检查代码问题、注入到编辑器，或直接执行命令看输出/报错。</pre>
</div>
`;

function applyLayoutMove() {
const codeCard = findCodeEditorCard();
if (codeCard && codeCard.id !== "studioMainWorkspace" && codeCard.id !== "studioRightLogColumn") {
  codeCard.setAttribute("data-studio-code-editor", "1");
}
if (!document.getElementById("studioTabBar")) {
  document.body.insertBefore(tabBar, document.body.firstChild);
}
if (!document.getElementById("studioMainWorkspace")) {
  tabBar.insertAdjacentElement("afterend", workspace);
}
if (!panel.parentElement || panel.parentElement !== workspace) {
  workspace.appendChild(panel);
}
if (!rightLogCol.parentElement || rightLogCol.parentElement !== workspace) {
  workspace.appendChild(rightLogCol);
}
keepLogCardInRightColumn();
injectTopLogSelectBtn();
dockLogSearchBarInsideCard();
if (!document.body.classList.contains("studio-mode-main") && !document.body.classList.contains("studio-mode-editor")) {
  document.body.classList.add("studio-mode-main");
}
}

applyLayoutMove();
setTimeout(applyLayoutMove, 400);
setTimeout(applyLayoutMove, 1200);

const tabMainBtn = document.getElementById("studioTabMain");
const tabEditorBtn = document.getElementById("studioTabEditor");

function switchTab(mode) {
applyLayoutMove();
const codeCard = findCodeEditorCard();
if (codeCard) {
  codeCard.setAttribute("data-studio-code-editor", "1");
  if (codeCard.parentElement === workspace || codeCard.parentElement === rightLogCol) {
    workspace.insertAdjacentElement("afterend", codeCard);
  }
}
if (mode === "editor") {
  document.body.classList.remove("studio-mode-main");
  document.body.classList.add("studio-mode-editor");
  tabEditorBtn.classList.add("active");
  tabMainBtn.classList.remove("active");
  if (codeCard) codeCard.style.setProperty("display", "block", "important");
} else {
  document.body.classList.remove("studio-mode-editor");
  document.body.classList.add("studio-mode-main");
  tabMainBtn.classList.add("active");
  tabEditorBtn.classList.remove("active");
  if (codeCard) codeCard.style.setProperty("display", "none", "important");
}
}

tabMainBtn.addEventListener("click", (e) => {
e.preventDefault();
e.stopPropagation();
switchTab("main");
});
tabEditorBtn.addEventListener("click", (e) => {
e.preventDefault();
e.stopPropagation();
switchTab("editor");
});

let hoveredZone = "top-left";
function detectZoneFromTarget(el) {
if (!el || !el.closest) return null;
if (el.closest("#studioTermPanel")) return "top-left";
if (el.closest("#studioRightLogColumn")) return "top-right";
return null;
}

document.addEventListener("mousemove", (e) => {
const z = detectZoneFromTarget(e.target);
if (z) { hoveredZone = z; return; }
hoveredZone = e.clientX < window.innerWidth * 0.5 ? "top-left" : "top-right";
}, { passive: true });

function findInputForZone(zone) {
const allInputs = Array.from(document.querySelectorAll('input[type="text"], input:not([type]), #studioFindInput'));
const byPlaceholder = (substrs) =>
  allInputs.find((inp) => substrs.some((s) => (inp.placeholder || "").includes(s)));
if (zone === "top-right") return byPlaceholder(["搜索日志并高亮", "搜索日志", "日志"]) || allInputs[1] || null;
return document.getElementById("studioFindInput") || byPlaceholder(["搜索当前区域", "检查"]) || null;
}

const termOutput = document.getElementById("termOutput");
const codeInput = document.getElementById("studioCodeInput");
const findBar = document.getElementById("studioFindBar");
const findInput = document.getElementById("studioFindInput");
const findCount = document.getElementById("studioFindCount");

let hits = [];
let hitIdx = -1;

const esc = (s) => s.replace(/[&<>"']/g, (c) => ({
"&": "&amp;", "<": "&c10;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
}[c]));

function getRawLog() {
if (termOutput.dataset.raw === undefined) termOutput.dataset.raw = termOutput.textContent || "";
return termOutput.dataset.raw;
}

function setRawLog(val) {
termOutput.dataset.raw = val;
renderOutput((findInput.value || "").trim());
}

function appendLog(line) {
const prev = getRawLog();
setRawLog(prev ? `${prev}\n${line}` : line);
termOutput.scrollTop = termOutput.scrollHeight;
}

document.getElementById("studioSelectOutputBtn").onclick = () => selectAnyElement(termOutput);
document.getElementById("studioSelectInputBtn").onclick = () => selectAnyElement(codeInput);

function renderOutput(query = "") {
const raw = getRawLog();
if (!query) {
  termOutput.innerHTML = esc(raw);
  hits = [];
  hitIdx = -1;
  findCount.textContent = "0/0";
  return;
}
const qEsc = query.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
termOutput.innerHTML = esc(raw).replace(
  new RegExp(`(${qEsc})`, "gi"),
  '<mark class="studio-hl">$1</mark>'
);
hits = Array.from(termOutput.querySelectorAll("mark.studio-hl"));
hitIdx = hits.length ? 0 : -1;
updateActive();
}

function updateActive() {
hits.forEach((el, i) => el.classList.toggle("active", i === hitIdx));
findCount.textContent = hits.length ? `${hitIdx + 1}/${hits.length}` : "0/0";
if (hitIdx >= 0 && hits[hitIdx]) hits[hitIdx].scrollIntoView({ block: "nearest", inline: "nearest" });
}

document.getElementById("studioClearLogsBtn").onclick = () => setRawLog("");
document.getElementById("studioClearInputBtn").onclick = () => {
codeInput.value = "";
codeInput.focus();
};

async function runDirect() {
const cmd = (codeInput.value || "").trim();
if (!cmd) return;
const stamp = new Date().toTimeString().slice(0, 8);
const runner = window.__studioExec || window.studioExec || window.runCmd;
if (typeof runner === "function") {
  try {
    const out = await runner(cmd);
    appendLog(`[${stamp}] $ ${cmd.split("\n")[0]}\n${String(out ?? "")}`);
  } catch (err) {
    appendLog(`[${stamp}] [ERROR] ${String(err)}`);
  }
  return;
}
try {
  const resp = await fetch("/api/panel_run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ cmd })
  });
  const data = await resp.json();
  const outText = data && (data.out ?? data.result ?? JSON.stringify(data, null, 2));
  appendLog(`[${stamp}] $ ${cmd.split("\n")[0]}\n${String(outText ?? "")}`);
} catch (err) {
  appendLog(`[${stamp}] [FETCH_ERROR] ${String(err)}`);
}
}

document.getElementById("studioRunBtn").onclick = runDirect;
codeInput.addEventListener("keydown", (e) => {
if (e.key === "Enter" && !e.shiftKey && !e.ctrlKey && !e.metaKey && !e.altKey) {
  e.preventDefault();
  runDirect();
}
});

window.addEventListener("keydown", (e) => {
if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "f") {
  e.preventDefault();
  keepLogCardInRightColumn();
  dockLogSearchBarInsideCard();
  const targetInp = findInputForZone(hoveredZone);
  if (targetInp && targetInp.id === "studioFindInput") findBar.style.display = "flex";
  if (targetInp) { targetInp.focus(); targetInp.select(); }
  setTimeout(() => {
    keepLogCardInRightColumn();
    dockLogSearchBarInsideCard();
  }, 50);
} else if (e.key === "Escape" && findBar.style.display === "flex") {
  findBar.style.display = "none";
  renderOutput("");
}
}, true);

document.getElementById("studioFindToggle").onclick = () => {
findBar.style.display = "flex";
findInput.focus();
findInput.select();
};
findInput.addEventListener("input", () => renderOutput(findInput.value.trim()));
document.getElementById("studioFindNext").onclick = () => {
if (!hits.length) return;
hitIdx = (hitIdx + 1) % hits.length;
updateActive();
};
document.getElementById("studioFindPrev").onclick = () => {
if (!hits.length) return;
hitIdx = (hitIdx - 1 + hits.length) % hits.length;
updateActive();
};
document.getElementById("studioFindClose").onclick = () => {
findBar.style.display = "none";
renderOutput("");
};

renderOutput("");
})();

document.addEventListener("click", function(e) {
var selBtn = e.target && e.target.closest ? e.target.closest("#studioSelectInputBtn") : null;
var clrBtn = e.target && e.target.closest ? e.target.closest("#studioClearInputBtn") : null;
var outEl = document.getElementById("termOutput");
if (selBtn && outEl) {
e.preventDefault();
var range = document.createRange();
range.selectNodeContents(outEl);
var sObj = window.getSelection();
if (sObj) { sObj.removeAllRanges(); sObj.addRange(range); }
}
if (clrBtn && outEl) {
e.preventDefault();
if (typeof setRawLog === "function") { setRawLog(""); }
else { outEl.textContent = ""; }
}
}, true);

document.addEventListener("click", function(e) {
var btn = e.target && e.target.closest ? e.target.closest("button, [role=tab], a") : null;
if (!btn) return;
var txt = (btn.textContent || "").trim();
if (txt.indexOf("代码编辑器") !== -1) {
setTimeout(function() {
  var panes = document.querySelectorAll("#studioEditorTabPane, #studioCodeEditorWrap, #studioEditorPanel, [id*=\"editor\" i][id*=\"pane\" i], [id*=\"editor\" i][id*=\"wrap\" i]");
  panes.forEach(function(el) {
    el.style.setProperty("display", "block", "important");
    el.style.setProperty("visibility", "visible", "important");
    el.style.setProperty("opacity", "1", "important");
  });
  var ta = document.querySelector("#studioEditorTabPane textarea, [id*=\"editor\" i] textarea");
  if (ta && !ta.value) {
    ta.placeholder = "代码编辑器已就绪，可在此查看或编辑代码...";
  }
}, 50);
}
}, true);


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
