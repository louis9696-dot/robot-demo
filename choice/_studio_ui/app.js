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
