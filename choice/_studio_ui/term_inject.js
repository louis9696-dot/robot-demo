(function () {
if (window.__studioTermInjectLoaded) return;
window.__studioTermInjectLoaded = true;

const style = document.createElement("style");
style.textContent = `
#studioTermPanel, #studioTermPanel * {
  user-select: text !important;
  -webkit-user-select: text !important;
}
#studioTermPanel {
  border: 1px solid #334155;
  border-radius: 8px;
  background: #0b1220;
  color: #e2e8f0;
  padding: 8px;
  font-family: Menlo, Monaco, Consolas, monospace;
}
#studioTermHeader {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}
#studioTermGrid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
#studioCodeInput {
  width: 100%;
  min-height: 105px;
  max-height: 200px;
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
  width: 170px;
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
document.head.appendChild(style);

const panel = document.createElement("div");
panel.id = "studioTermPanel";
panel.innerHTML = `
<div id="studioTermHeader">
  <span style="font-weight:600;color:#e2e8f0;">代码注入与问题终端</span>
  <button id="studioFindToggle" type="button" style="font-size:11px;cursor:pointer;">查找 (Ctrl/Cmd+F)</button>
</div>
<div id="studioFindBar">
  <input id="studioFindInput" type="text" placeholder="搜索关键词..." />
  <span id="studioFindCount">0/0</span>
  <button id="studioFindPrev" type="button">↑</button>
  <button id="studioFindNext" type="button">↓</button>
  <button id="studioFindClose" type="button">✕</button>
</div>
<div id="studioTermGrid">
  <textarea id="studioCodeInput" placeholder="输入要注入的代码片段或终端命令..."></textarea>
  <pre id="termOutput" style="min-height:105px;max-height:200px;margin:0;background:#020617;color:#93c5fd;border:1px solid #334155;border-radius:6px;padding:8px;font-family:Menlo,Monaco,Consolas,monospace;font-size:12px;overflow:auto;white-space:pre-wrap;">[终端就绪] 可检查代码问题、注入到编辑器，或直接执行命令看输出/报错。</pre>
</div>
`;

const anchor = document.querySelector("#studio-terminal-root") || document.body;
anchor.appendChild(panel);

const termOutput = document.getElementById("termOutput");
const findBar = document.getElementById("studioFindBar");
const findInput = document.getElementById("studioFindInput");
const findCount = document.getElementById("studioFindCount");

let rawOutputText = termOutput.textContent || "";
let hits = [];
let hitIdx = -1;

const esc = (s) => s.replace(/[&<>"']/g, (c) => ({
"&": "&amp;", "<": "&c10;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
}[c]));

function renderOutput(query = "") {
rawOutputText = termOutput.dataset.raw || rawOutputText;
termOutput.dataset.raw = rawOutputText;
if (!query) {
  termOutput.innerHTML = esc(rawOutputText);
  hits = [];
  hitIdx = -1;
  findCount.textContent = "0/0";
  return;
}
const qEsc = query.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
termOutput.innerHTML = esc(rawOutputText).replace(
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
if (hitIdx >= 0 && hits[hitIdx]) {
  hits[hitIdx].scrollIntoView({ block: "nearest", inline: "nearest" });
}
}

window.addEventListener("keydown", (e) => {
if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "f") {
  e.preventDefault();
  findBar.style.display = "flex";
  findInput.focus();
  findInput.select();
} else if (e.key === "Escape" && findBar.style.display === "flex") {
  findBar.style.display = "none";
  renderOutput("");
}
});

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
})();
