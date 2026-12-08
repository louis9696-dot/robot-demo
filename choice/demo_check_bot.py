from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
def _has_explicit_query_scope(text: str) -> bool:
    t = (text or "").replace(" ")
    return ("是否正常" in t) or ("当天内" in t)


from datetime import date, datetime, timedelta
from playwright.async_api import async_playwright
from telethon import TelegramClient, events
from typing import Optional
import asyncio
import sys as _sys_ccg_c
if '/path/to/robot_v2_demo' not in _sys_ccg_c.path:
    _sys_ccg_c.path.insert(0, '/path/to/robot_v2_demo')
from cross_chat_guard import watch_other_chat_and_recall as _ccg_watch_c, is_cross_task_stopped as _ccg_stopped_c
DEMO_CROSS_CHECK_MAP: dict[int, int] = {}
import re
from pathlib import Path
import os
import asyncio as _asyncio
_DEMO_BACKEND_LOOP = None
_WAIT_SENT_KEYS = set()
# === SKIP_PHOTO_OR_FILE_GUARD ===
def _has_photo_or_file(event_or_msg) -> bool:
    if event_or_msg is None:
        return False
    objs = [event_or_msg]
    inner_msg = getattr(event_or_msg, "message", None)
    if inner_msg is not None and inner_msg is not event_or_msg:
        objs.append(inner_msg)
    for o in objs:
        if getattr(o, "photo", None) is not None or getattr(o, "document", None) is not None:
            return True
        media = getattr(o, "media", None)
        if media is not None:
            m_name = type(media).__name__
            if m_name in ("MessageMediaPhoto", "MessageMediaDocument") or getattr(media, "photo", None) is not None or getattr(media, "document", None) is not None:
                return True
    return False
# === PREV1_SELF_WAIT_ONLY ===
import re as _p1s_re
_P1S_WAIT_PAT = _p1s_re.compile(r"(?:^|[\s，。~！!])(?:请?稍等)")
_P1S_MY_ID_CACHE = None

async def _p1s_get_my_id(client):
    global _P1S_MY_ID_CACHE
    if _P1S_MY_ID_CACHE is not None:
        return _P1S_MY_ID_CACHE
    try:
        me = await client.get_me()
        uid = getattr(me, "id", None)
        if uid is not None:
            _P1S_MY_ID_CACHE = int(uid)
    except Exception:
        pass
    return _P1S_MY_ID_CACHE

async def _p1s_prev_msg_is_my_wait(client, chat_id: int) -> bool:
    try:
        msgs = await client.get_messages(int(chat_id), limit=1)
        if not msgs:
            return False
        m = msgs[0]
        if getattr(m, "out", None) is False:
            return False
        my_id = await _p1s_get_my_id(client)
        sid = getattr(m, "sender_id", None)
        if sid is None and getattr(m, "from_id", None) is not None:
            sid = getattr(m.from_id, "user_id", None)
        is_self = bool(getattr(m, "out", False)) or (my_id is not None and sid is not None and int(sid) == int(my_id))
        if not is_self:
            return False
        txt = (getattr(m, "raw_text", None) or getattr(m, "message", None) or "").strip()
        return bool(_P1S_WAIT_PAT.search(txt))
    except Exception:
        return False

async def _send_wait_once(client, event):
    try:
        if _has_photo_or_file(event):
            print(f"[SKIP_MEDIA] src=send_wait_once chat={getattr(event, 'chat_id', None)} msg_id={getattr(getattr(event, 'message', None), 'id', None)} (photo/file -> skip wait & task)", flush=True)
            return
        chat_id = getattr(event, 'chat_id', None)
        msg = getattr(event, 'message', None)
        msg_id = getattr(msg, 'id', None)
        if not client or not chat_id:
            return
        key = (chat_id, msg_id)
        if msg_id and key in _WAIT_SENT_KEYS:
            return
        if msg_id:
            _WAIT_SENT_KEYS.add(key)
            if len(_WAIT_SENT_KEYS) > 5000:
                _WAIT_SENT_KEYS.clear()
        await asyncio.sleep(1.0)
        if await _p1s_prev_msg_is_my_wait(client, chat_id):
            print(f"[SKIP_DUP_WAIT] prev1_self_only src=demo_once chat={chat_id} msg_id={msg_id} (continue task)", flush=True)
        else:
            await _cool_1s_before_next(1.0)
            await client.send_message(chat_id, '稍等')
            await _mark_task_sent_now()
    except Exception as _se:
        print(f'[WARN][SEND_WAIT_ONCE] {_se}', flush=True)

# === RECALL_WAIT_AND_CANCEL_DEMO_QUERY ===
import time as _time_rwcq

_RWCQ_RECALLED_WAIT_KEYS = set()
_RWCQ_CANCELLED_MSG_KEYS = set()
_RWCQ_CANCELLED_CHAT_UNTIL = {}

def _rwcq_mark_cancelled(chat_id, ref_msg_id=None, ttl_sec=180.0):
    now = _time_rwcq.monotonic()
    if chat_id is not None:
        _RWCQ_CANCELLED_CHAT_UNTIL[chat_id] = now + ttl_sec
    if chat_id is not None and ref_msg_id:
        _RWCQ_CANCELLED_MSG_KEYS.add((chat_id, ref_msg_id))
        if len(_RWCQ_CANCELLED_MSG_KEYS) > 5000:
            _RWCQ_CANCELLED_MSG_KEYS.clear()

def _rwcq_is_cancelled(chat_id, ref_msg_id=None):
    if chat_id is None:
        return False
    now = _time_rwcq.monotonic()
    if ref_msg_id and (chat_id, ref_msg_id) in _RWCQ_CANCELLED_MSG_KEYS:
        return True
    until = _RWCQ_CANCELLED_CHAT_UNTIL.get(chat_id, 0.0)
    if until > now:
        return True
    if chat_id in _RWCQ_CANCELLED_CHAT_UNTIL and until <= now:
        _RWCQ_CANCELLED_CHAT_UNTIL.pop(chat_id, None)
    return False

async def _rwcq_is_coworker_msg(client, msg):
    if msg is None or getattr(msg, "out", False):
        return False
    sender_id = getattr(msg, "sender_id", None)
    wm_set = set(globals().get("WORKMATE_IDS") or set())
    if sender_id is not None and sender_id in wm_set:
        return True
    if "_v42_is_cw_msg" in globals():
        try:
            ok, _ = await globals()["_v42_is_cw_msg"](client, msg)
            if ok:
                return True
        except Exception:
            pass
    return False

async def _rwcq_watch_and_recall_wait(client, chat_id, ref_msg_id, wait_msg, delay_sec=1.8):
    wait_msg_id = getattr(wait_msg, "id", 0) or 0
    if not client or not chat_id or not wait_msg_id:
        return False

    await asyncio.sleep(delay_sec)

    try:
        recent_msgs = await client.get_messages(chat_id, min_id=(ref_msg_id or 0), limit=15)
    except Exception:
        recent_msgs = []

    coworker_acted = False
    for rm in (recent_msgs or []):
        rm_id = getattr(rm, "id", 0) or 0
        if not rm_id or rm_id == wait_msg_id:
            continue
        if await _rwcq_is_coworker_msg(client, rm):
            coworker_acted = True
            break

    if not coworker_acted and "_v42_should_block_by_cw" in globals():
        try:
            blk, _ = await globals()["_v42_should_block_by_cw"](client, chat_id, ref_msg_id or 0)
            if blk:
                coworker_acted = True
        except Exception:
            pass

    if not coworker_acted:
        return False

    _rwcq_mark_cancelled(chat_id, ref_msg_id)
    wkey = (chat_id, wait_msg_id)
    if wkey in _RWCQ_RECALLED_WAIT_KEYS:
        return True
    _RWCQ_RECALLED_WAIT_KEYS.add(wkey)
    if len(_RWCQ_RECALLED_WAIT_KEYS) > 5000:
        _RWCQ_RECALLED_WAIT_KEYS.clear()

    try:
        await client.delete_messages(chat_id, [wait_msg_id], revoke=True)
        print(f"[RECALL_WAIT_CW] client_chat={chat_id} ref_id={ref_msg_id} recalled msg_id={wait_msg_id} (query blocked)", flush=True)
        return True
    except Exception as e:
        print(f"[RECALL_WAIT_ERR] client_chat={chat_id} err={e!r}", flush=True)
        return False


async def _demo_wait_and_guard_prev1(client, event) -> bool:
    chat_id = getattr(event, "chat_id", None)
    ref_id = getattr(event, "id", None)
    if not chat_id:
        return True
    wait_msg = None
    if await _p1s_prev_msg_is_my_wait(client, chat_id):
        print(f"[SKIP_DUP_WAIT] prev1_self_only src=demo_guard chat={chat_id} ref_id={ref_id} (continue task)", flush=True)
        return True
    try:
        await _cool_1s_before_next(1.0)
        from datetime import datetime as _dt_local_wait
        wait_msg = await client.send_message(chat_id, "稍等")
        wait_local_dt = _dt_local_wait.now()
        await _mark_task_sent_now()
    except Exception as e:
        print(f"[WARN][DEMO_SEND_WAIT] chat={chat_id} err={e!r}", flush=True)
        return True

    wait_id = getattr(wait_msg, "id", None)
    if not wait_id:
        return True

    await asyncio.sleep(1.0)
    try:
        prev_msgs = await client.get_messages(int(chat_id), max_id=int(wait_id), limit=1)
    except Exception:
        return True

    if prev_msgs:
        pm = prev_msgs[0]
        sid = getattr(pm, "sender_id", None)
        if sid is None and getattr(pm, "from_id", None) is not None:
            sid = getattr(pm.from_id, "user_id", None)
        my_id = None
        try:
            me = await client.get_me()
            my_id = getattr(me, "id", None)
        except Exception:
            pass
        cw_ids = set(WORKMATE_IDS or set())
        cw_names = {str(x).strip().lstrip("@").lower() for x in (globals().get("_V42_CW_UNAMES") or set())}
        uname = ""
        try:
            snd = getattr(pm, "sender", None)
            if snd is None and callable(getattr(pm, "get_sender", None)):
                snd = await pm.get_sender()
            uname = (getattr(snd, "username") or "").strip().lstrip("@").lower()
        except Exception:
            uname = ""
        is_cw = bool(
            my_id is not None
            and sid != my_id
            and ((sid is not None and sid in cw_ids) or (uname and uname in cw_names))
        )
        if is_cw:
            prev_dt = getattr(pm, "date", None)
            w_cmp = locals().get("wait_local_dt")
            p_cmp = (
                prev_dt.astimezone().replace(tzinfo=None)
                if getattr(prev_dt, "tzinfo", None) is not None
                else prev_dt
            )
            should_recall = True
            if w_cmp is not None and p_cmp is not None:
                should_recall = (p_cmp < w_cmp)
            if should_recall:
                if "_rwcq_mark_cancelled" in globals():
                    try:
                        _rwcq_mark_cancelled(chat_id, ref_id)
                    except Exception:
                        pass
                try:
                    await client.delete_messages(int(chat_id), [int(wait_id)], revoke=True)
                    w_mmss = w_cmp.strftime("%M:%S") if w_cmp else "None"
                    p_mmss = p_cmp.strftime("%M:%S") if p_cmp else "None"
                    print(f"[DEMO_RECALL_PREV1_MMSS_OK] chat={chat_id} wait_id={wait_id} prev_id={getattr(pm, 'id', None)} cw_sid={sid} prev_mmss={p_mmss} wait_mmss={w_mmss}", flush=True)
                except Exception as e:
                    print(f"[WARN][DEMO_RECALL_PREV1_DEL] chat={chat_id} wait_id={wait_id} err={e!r}", flush=True)
                return False
        _p = locals().get("p_cmp")
        _w = locals().get("w_cmp")
        _ps = _p.isoformat() if hasattr(_p, "isoformat") else str(_p)
        _ws = _w.isoformat() if hasattr(_w, "isoformat") else str(_w)
        print(
            "[DEMO_NO_RECALL] chat=" + str(chat_id)
            + " wait_id=" + str(wait_id)
            + " prev_id=" + str(getattr(pm, "id", None))
            + " sid=" + str(sid)
            + " my_id=" + str(my_id)
            + " uname=" + repr(uname)
            + " is_cw=" + str(is_cw)
            + " p_cmp=" + _ps
            + " w_cmp=" + _ws,
            flush=True,
        )
    return True

async def _unified_1s_coworker_gate(client, event, send_wait=True):
    try:
        await _asyncio.sleep(1.5)
        chat_id = getattr(event, 'chat_id', None)
        msg = getattr(event, 'message', None)
        client_msg_id = getattr(msg, 'id', None)
        client_sender_id = getattr(event, 'sender_id', None)
        if not client or not chat_id:
            return True
        me = await client.get_me()
        my_id = getattr(me, 'id', None)
        msgs = await client.get_messages(chat_id, limit=12)
        for m in (msgs or []):
            mid = getattr(m, 'id', 0) or 0
            if client_msg_id and mid <= client_msg_id:
                continue
            if getattr(m, 'out', False):
                continue
            sid = getattr(m, 'sender_id', None)
            if my_id and sid == my_id:
                continue
            if client_sender_id and sid == client_sender_id:
                continue
            _cw_unames = {
                "demo_staff_09", "demo_staff_08", "demo_staff_07", "demo_staff_03", "demo_staff_10",
                "demo_staff_05", "demo_staff_11", "demo_staff_01", "demo_staff_12",
                "demo_staff_04", "demo_staff_02", "demo_staff_06",
            }
            _s_obj = getattr(m, 'sender', None)
            _uname = (getattr(_s_obj, 'username', None) or '').strip().lstrip('@').lower()
            _cw_ids = globals().get('COWORKER_IDS') or globals().get('coworker_ids') or set()
            _is_real_cw = (sid is not None and sid in _cw_ids) or bool(_uname and _uname in _cw_unames)
            if not _is_real_cw:
                continue
            txt = (getattr(m, 'message', '') or getattr(m, 'raw_text', '') or '').strip()
            if txt:
                print(f'[ABORT_TASK_1S] Coworker replied in chat={chat_id}, skip wait & task: {txt[:30]}', flush=True)
                return False
        if send_wait:
            await _send_wait_once(client, event)
        return True
    except Exception as _e:
        print(f'[WARN][UNIFIED_1S_GATE] {_e}', flush=True)
        if send_wait:
            await _send_wait_once(client, event)
        return True

def _load_demo_env():
    ef = Path(__file__).resolve().parent.parent / "relay/.env"
    if ef.exists():
        for raw in ef.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = raw.strip()
            if s and not s.startswith("#") and "=" in s:
                k, v = s.split("=", 1)
                import os
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
_load_demo_env()

API_ID = int(os.environ.get("TG_API_ID", "0"))
API_HASH = os.environ.get("TG_API_HASH")
SESSION_FILE = os.environ.get(
    "DEMO_TG_SESSION",
    str(Path.home() / "robot_v2_demo/demo/demo_session"),
)

DEMO_USER = os.environ.get("DEMO_USER", "demo_user")
DEMO_PASS = os.environ.get("DEMO_PASS", "DEMO_PASS_PLACEHOLDER")
WORKMATE_IDS = {
    int(x.strip())
    for x in os.environ.get("WORKMATE_IDS").split(",")
    if x.strip().isdigit()
}

PROFILE_DIR = str(Path.home() / "tg_hedging_test/pw_profile")
DOWNLOAD_DIR = Path(__file__).resolve().parent / "downloads"
HEDGING_URL = "https://demo.example.com/hedging"

PROVIDER_PAT = re.compile(r"(?:^|[^A-Za-z0-9])(demoplat|c01|c02|c15)(?:[^A-Za-z0-9]|$)", re.I)
QUERY_KW_PAT = re.compile(
    r"(互核|平衡|平衡|查订单|查订单|查7天|查七天|查异常|查異常|异常|異常|7天|七天|是否正常|订单正常|订单正常)",
    re.I,
)

pw_lock = asyncio.Lock()
pw_inst = None
pw_ctx = None
pw_page = None


_RELAY_MOD = None

def _get_relay_mod():
    global _RELAY_MOD
    if _RELAY_MOD is not None:
        return _RELAY_MOD
    try:
        import importlib.util
        rb_path = Path(__file__).resolve().parent.parent / "relay/relay_main.py"
        if rb_path.exists():
            spec = importlib.util.spec_from_file_location("relay_bot_shared", str(rb_path))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            _RELAY_MOD = mod
    except Exception as e:
        print(f"[RELAY_IMPORT_WARN] {e}")
    return _RELAY_MOD

def extract_username(text: str, chat_title: str = "") -> str:
    import re as _re
    prefixes = ("c03|c02", "c04", "c05", "c16", "c06", "c07", "c08", "c01|c02", "c09")
    blocked = {"demoplat", "demoplats", "c01|c02", "c15", "v_demo_01", "v_demo_02", "v_demo_02", "v_demo_19", "v_demo_20", "v_demo_11", "v_demo_06", "v_demo_08", "v_demo_15", "v_demo_04", "v_demo_03"}
    raw = text or ""

    for pat in (
        r"会员账号\s*[:：]\s*([A-Za-z0-9_]{3,24})",
        r"会员帐号\s*[:：]\s*([A-Za-z0-9_]{3,24})",
    ):
        m_vip = _re.search(pat, raw)
        if m_vip:
            c = m_vip.group(1).strip()
            if c.lower() not in blocked and not c.lower().startswith("demo_skip_acct"):
                return c

    toks = _re.findall(r"[A-Za-z]{2}\d{1,3}[A-Za-z0-9_]*|[A-Za-z][A-Za-z0-9_]{3,23}", raw)
    filt = [t for t in toks if t.lower() not in blocked and not t.lower().startswith("demo_skip_acct")]

    v_mg = _re.match(r"^([A-Za-z]{2})(\d{1,3})", (chat_title or "").strip().lower())
    if v_mg and v_mg.group(1) in prefixes and 1 <= int(v_mg.group(2)) <= 100:
        k4 = f"{v_mg.group(1)}{int(v_mg.group(2)):02d}"[:4]
        k3 = f"{v_mg.group(1)}{int(v_mg.group(2)):02d}"[:3]
        for t in filt:
            if t.lower().startswith(k4) or t.lower().startswith(k3):
                return t

    for t in filt:
        low = t.lower()
        for pfx in prefixes:
            if low.startswith(pfx):
                return t

    for m_other in _re.finditer(r"(?:玩家账号|账号)[\s:：]+([A-Za-z0-9_]{3,24})", raw):
        c = m_other.group(1).strip()
        if c.lower() not in blocked and not c.lower().startswith("demo_skip_acct"):
            return c

    return ""



async def is_locked_out(page) -> bool:
    try:
        if "login" in (page.url or "").lower():
            return True
        pw_cnt = await page.locator("input[type='password']").filter(visible=True).count()
        submit_cnt = await page.locator("button:has-text('提交'), input[type='submit'], button[type='submit']").filter(visible=True).count()
        return pw_cnt > 0 and submit_cnt > 0
    except Exception:
        return False


async def ensure_logged_in(page):
    if not await is_locked_out(page):
        return False
    print("[AUTH] Backend lockout/login detected — logging in automatically...")
    u_inp = page.locator("input[type='text'], input:not([type])").filter(visible=True).first
    p_inp = page.locator("input[type='password']").filter(visible=True).first
    if await u_inp.count() > 0:
        await u_inp.click()
        await page.keyboard.press("Meta+a")
        await u_inp.fill(DEMO_USER)
    if await p_inp.count() > 0:
        await p_inp.click()
        await page.keyboard.press("Meta+a")
        await p_inp.fill(DEMO_PASS)

    sub_btn = page.locator("button:has-text('提交'), button[type='submit'], input[type='submit']").filter(visible=True).first
    if await sub_btn.count() > 0:
        await sub_btn.click()
    else:
        await page.keyboard.press("Enter")

    await page.wait_for_timeout(2500)
    if "hedging" not in (page.url or ""):
        await page.goto(HEDGING_URL, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(1200)
    print(f"[AUTH] Re-login complete. Current URL: {page.url}")
    return True


async def get_hedging_page():
    global pw_inst, pw_ctx, pw_page
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    if pw_page is not None and not pw_page.is_closed():
        await open_hedging_menu(pw_page)
        await ensure_logged_in(pw_page)
        return pw_page

    if pw_inst is None:
        pw_inst = await async_playwright().start()
    if pw_ctx is None:
        pw_ctx = await pw_inst.chromium.launch_persistent_context(
            PROFILE_DIR,
            headless=False,
            accept_downloads=True,
            args=["--disable-blink-features=AutomationControlled"],
        )
    pages = pw_ctx.pages
    pw_page = pages[0] if pages else await pw_ctx.new_page()
    if "hedging" not in (pw_page.url or ""):
        await pw_page.goto(HEDGING_URL, wait_until="domcontentloaded", timeout=30000)

    await pw_page.wait_for_timeout(1500)
    await ensure_logged_in(pw_page)
    print(f"[BROWSER] Ready at: {pw_page.url}")
    return pw_page


async def _set_single_date_input(page, idx: int, val: str):
    visible_inputs = page.locator("input[type='text'], input:not([type])").filter(visible=True)
    cnt = await visible_inputs.count()
    if cnt <= idx:
        print(f"[DATE] Skip idx={idx}: only {cnt} visible inputs found")
        return
    loc = visible_inputs.nth(idx)
    await loc.scroll_into_view_if_needed()
    await loc.click()
    await page.keyboard.press("Meta+a")
    await page.keyboard.type(val, delay=10)
    await page.keyboard.press("Tab")
    await page.evaluate(
        """([i, v]) => {
            const inputs = Array.from(document.querySelectorAll("input[type='text'], input:not([type])")).filter(el => {
                const r = el.getBoundingClientRect();
                const s = getComputedStyle(el);
                return r.width > 0 && r.height > 0 && s.display !== "none" && s.visibility !== "hidden" && el.id !== "exportFileName";
            });
            const el = inputs[i];
            if (!el) return;
            el.removeAttribute("readonly");
            const desc = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value");
            if (desc && desc.set) desc.set.call(el, v);
            else el.value = v;
            el.dispatchEvent(new Event("input", { bubbles: true }));
            el.dispatchEvent(new Event("change", { bubbles: true }));
            el.dispatchEvent(new Event("blur", { bubbles: true }));
        }"
        [idx, val],
    )



async def open_hedging_menu(page):
    if "hedging" in (page.url or ""):
        return
    for settings_label in ("設置", "设置"):
        loc = page.locator(f"text={settings_label}").filter(visible=True).first
        if await loc.count() > 0:
            try:
                await loc.click()
                await page.wait_for_timeout(400)
                break
            except Exception:
                pass
    for menu_label in ("平衡监控", "平衡监控"):
        loc = page.locator(f"text={menu_label}").filter(visible=True).first
        if await loc.count() > 0:
            try:
                await loc.click()
                await page.wait_for_timeout(1200)
                break
            except Exception:
                pass
    if "hedging" not in (page.url or ""):
        await page.goto(HEDGING_URL, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(1000)

async def ensure_7d_dates(page):
    _utc4_today = datetime.now(timezone(timedelta(hours=-4))).date()
    sd = _utc4_today - timedelta(days=7)
    td = _utc4_today
    sv = f"{sd.isoformat()} 00:00:00"
    ev = f"{td.isoformat()} 23:59:59"

    await page.locator("input").first.wait_for(state="attached", timeout=15000)
    await _set_single_date_input(page, 0, sv)
    await _set_single_date_input(page, 1, ev)
    print(f"[DATE] Set 7-day range: {sv} -> {ev}")


async def export_data_file(page, acct: str) -> Optional[str]:
    exp_btn = page.locator("button:has-text('導出數據'), a:has-text('導出數據'), :text-is('導出數據')").filter(visible=True).first
    if await exp_btn.count() == 0:
        exp_btn = page.locator(":text('導出數據')").filter(visible=True).first
    if await exp_btn.count() == 0:
        return None
    try:
        async with page.expect_download(timeout=20000) as dl_info:
            await exp_btn.click(force=True)
        dl = await dl_info.value
        fname = dl.suggested_filename or f"hedging_{acct}.xlsx"
        out_path = str(DOWNLOAD_DIR / f"{acct}_{fname}")
        await dl.save_as(out_path)
        return out_path
    except Exception:
        return None


async def _perform_search_once(page, acct: str):
    await ensure_7d_dates(page)

    box = page.locator("input[placeholder*='隔開']").filter(visible=True).first
    if await box.count() == 0:
        box = page.locator("input[placeholder*='帳號'], input[placeholder*='账号']").filter(visible=True).first
    if await box.count() == 0:
        box = page.locator("input[type='text'], input:not([type])").filter(visible=True).nth(2)

    await box.wait_for(state="visible", timeout=15000)
    await box.click()
    await box.fill("")
    await box.fill(acct)
    await box.press("Tab")

    btn = page.get_by_role("button", name="查詢").filter(visible=True).first
    if await btn.count() == 0:
        btn = page.locator("button:has-text('查詢'), button:has-text('查询'), :text-is('查詢')").filter(visible=True).first
    await btn.click()
    _ev_obj = locals().get("event")
    _ev_cid = getattr(_ev_obj, "chat_id", None)
    _ev_mid = getattr(_ev_obj, "id", None)
    if _ev_cid and _ccg_stopped_c(_ev_cid, _ev_mid):
        print(f"[DEMO_CROSS_ABORT_SEARCH] chat={_ev_cid} acc={acct}", flush=True)
        return
    print(f"[SEARCH] Queried account: {acct}")
    await asyncio.sleep(4.0)


async def run_demo_backend_check(acct: str):
    async with pw_lock:
        page = await get_hedging_page()

        for attempt in range(2):
            if await ensure_logged_in(page):
                if "hedging" not in (page.url or ""):
                    await page.goto(HEDGING_URL, wait_until="domcontentloaded", timeout=30000)
            try:
                await _perform_search_once(page, acct)
            except Exception as e:
                if attempt == 0 and await is_locked_out(page):
                    print(f"[RETRY] Lockout interrupted search for {acct}: {e}")
                    await ensure_logged_in(page)
                    continue
                raise

            # If lockout happened right during/after search, re-login, set dates, input, and search again
            if await is_locked_out(page):
                print(f"[RETRY] Session locked out during query for {acct} — re-logging and retrying...")
                await ensure_logged_in(page)
                await _perform_search_once(page, acct)

            body_text = ""
            try:
                body_text = (await page.locator("body").inner_text(timeout=4000)) or ""
            except Exception:
                pass

            if ("無記錄" in body_text) or ("无记录" in body_text):
                return ("经查询，暂无平衡记录，订单正常", None)
            if ("平衡开始时间" in body_text) and ("平衡会员账号" in body_text):
                exported = await export_data_file(page, acct)
                if await is_locked_out(page):
                    print(f"[RETRY] Session locked out during export for {acct} — re-logging and retrying...")
                    await ensure_logged_in(page)
                    await _perform_search_once(page, acct)
                    exported = await export_data_file(page, acct)
                return ("有互核", exported)

            if attempt == 0:
                print(f"[RETRY] Unexpected empty/transition page for {acct}, retrying once...")
                await asyncio.sleep(1.5)
                continue

        return (None, None)



async def already_has_wait_recently(client, chat_id, limit: int = 8) -> bool:
    try:
        async for m in client.iter_messages(chat_id, limit=limit):
            txt = (getattr(m, "raw_text", None) or getattr(m, "message", None) or "").strip()
            if re.search(r"(?:^|[\s，。~！!])(?:请?稍等)", txt):
                return True
    except Exception:
        pass
    return False


import re as _re_nw
_NW_C=_re_nw.compile(r"(?i)(?:zr2611|zc2611)")
_NW_A=_re_nw.compile(r"(?i)(?<![a-z0-9_])(?:(?:c01|c02|c09|c06|c04|c08|c03|c02|d10|c16|c05|c10|c07|c11|c12)[a-z0-9_]+|[a-z]{2,8}[0-9]{2,})(?![a-z0-9_])")
_NW_V=_re_nw.compile(r"(?i)(?<![a-z0-9_])(?:v_demo_02?|v_demo_02|v_demo_15|v_demo_01|v_demo_19|v_demo_11|v_demo_06|v_demo_08|v_demo_20|v_demo_03|v_demo_04|demoplat|c15|c01|c02|c09|c06|c04|c08|c03|c02|c16|c05|c10|c07|c11|c12)(?![a-z0-9_])|Demo_VendorG|游艺")
def _skip_nw(t):
 s=(t or "").strip()
 return bool(s and _NW_C.search(s) and (_NW_A.search(s) or _NW_V.search(s)))
async def send_standalone_wait(client, chat_id):
    if await already_has_wait_recently(client, chat_id):
        print(f"[WAIT] Skipped 稍等 in {chat_id} (already sent recently)")
        return
    await asyncio.sleep(1.0)
    await _cool_1s_before_next(1.0)
    await client.send_message(chat_id, "稍等")
    await _mark_task_sent_now()
    print(f"[WAIT] Sent standalone 稍等 in {chat_id}")



_DEMO_QUEUES = {}

def _get_demo_queue():
    loop = asyncio.get_running_loop()
    q = _DEMO_QUEUES.get(id(loop))
    if q is None:
        q = asyncio.Queue()
        _DEMO_QUEUES[id(loop)] = q
    return q

async def _queue_worker_loop(handler_coro_fn):
    while True:
        item = await _get_demo_queue().get()
        try:
            await handler_coro_fn(item)
        except Exception as e:
            print(f"[QUEUE_ERR] {e}")
        finally:
            _get_demo_queue().task_done()


def _bind_demo_loop():
    global _DEMO_BACKEND_LOOP
    try:
        _DEMO_BACKEND_LOOP = asyncio.get_running_loop()
    except Exception:
        pass

import time as _time_mod

_CHAT_WAIT_LAST_TS = {}
_CHAT_WAIT_COOLDOWN_SEC = 15.0

def _should_send_group_wait_once(chat_id, cooldown: float = _CHAT_WAIT_COOLDOWN_SEC) -> bool:
    now = _time_mod.monotonic()
    last = _CHAT_WAIT_LAST_TS.get(chat_id)
    if last is not None and (now - last) < cooldown:
        return False
    _CHAT_WAIT_LAST_TS[chat_id] = now
    return True


def _extract_bbin_only_account(text: str) -> str:
    import re
    s = (text or "").strip()
    if not s:
        return s
    m = re.search(r"(?:会员账号|三方平台账户|平台账户|账号|玩家名称|玩家账号)\s*[:：]?\s*([a-zA-Z0-9_-]{3,32})", s)
    if m:
        return m.group(1).strip()
    tokens = re.findall(r"\b[a-zA-Z][a-zA-Z0-9_-]{3,28}\b", s)
    for tok in tokens:
        low = tok.lower()
        if low not in {"v_demo_15", "demoplat", "realman", "elegame"}:
            return tok.strip()
    return s.splitlines()[0].strip()

def _finalize_vendor_forward_text(vendor_title: str, kw: str, text: str) -> str:
    vt = (vendor_title or "").lower()
    k = (kw or "").lower()
    if ("v_demo_15异常用户" in vt) or ("v_demo_15" in vt and "异常" in vt) or (k == "v_demo_15" and "查询异常用户" in vt):
        return _extract_bbin_only_account(text)
    return text


def _clean_single_7d_suffix(text: str) -> str:
    s = (text or "").strip()
    if not s:
        return s
    s = re.sub(r"查询最查\s*7\s*天订单是否正常订单是否异常", "查询最近一周订单是否异常", s)
    if re.search(r"(?:最近|近|这|本)?\s*(?:一|1|三|3|七|7|几|十)?\s*(?:周|週|天|日)|当日|昨日|今日|今天|昨天|是否正常|是否异常|有无异常|有没有异常|订单是否|下注是否|投注是否|待结算|赠送轮次|赠送回合|对刷|对压", s):
        return "\n".join(ln.rstrip() for ln in s.splitlines() if ln.strip())
    lines = [ln.rstrip() for ln in s.splitlines() if ln.strip() and not re.fullmatch(r"查\s*7\s*天(?:订单|订单|单)?\s*是否正常", ln.strip())]
    lines.append("查7天订单是否正常")
    return "\n".join(lines)

async def _process_demo_queue_item(item):
    client, event, acct = item
    try:
        _q_cid = getattr(event, "chat_id", None)
        _q_rid = getattr(getattr(event, "message", None), "id", None) or getattr(event, "id", None)
        if _rwcq_is_cancelled(_q_cid, _q_rid):
            print(f"[SKIP_BACKEND_RECALLED] chat={_q_cid} ref_id={_q_rid} acct={acct}", flush=True)
            return
        reply_text, file_path = await run_demo_backend_check(acct)
    except Exception as e:
        print(f"[ERR] Backend check failed for {acct}: {e}", flush=True)
        return
    print(f"[RESULT] acct={acct} -> {reply_text}, file={file_path}", flush=True)
    _r_cid = getattr(event, "chat_id", None)
    _r_rid = getattr(getattr(event, "message", None), "id", None) or getattr(event, "id", None)
    if _rwcq_is_cancelled(_r_cid, _r_rid):
        print(f"[BLOCK_REPLY_RECALLED] chat={_r_cid} ref_id={_r_rid} acct={acct}", flush=True)
        return
    if reply_text == "经查询，暂无平衡记录，订单正常":
        await _cool_1s_before_next(1.0)
        await event.reply("demoplat 经查询，暂无平衡记录，订单正常")
        await _mark_task_sent_now()
    elif reply_text == "有互核":
        if file_path and os.path.exists(file_path):
            await _pace_wait_and_mark("demoplat", 2.0)
            await _cool_1s_before_next(1.0)
            await client.send_file(event.chat_id, file_path, caption="有互核", reply_to=event.id)
            await _mark_task_sent_now()
        else:
            await _cool_1s_before_next(1.0)
            await event.reply("有互核")
            await _mark_task_sent_now()


import json as _pace_json, time as _pace_time
_PACE_FILE = Path("/tmp/robot_v2_send_pace.json")
# === BOTH_1S_COOLDOWN_START ===
import asyncio as _cd_asyncio, time as _cd_time
_TASK_SEND_LOCK = _cd_asyncio.Lock()
_LAST_TASK_SEND_TS = 0.0

async def _cool_1s_before_next(min_gap=1.0):
    async with _TASK_SEND_LOCK:
        w = min_gap - (_cd_time.monotonic() - _LAST_TASK_SEND_TS)
        if w > 0: await asyncio.sleep(w)

async def _mark_task_sent_now():
    async with _TASK_SEND_LOCK:
        global _LAST_TASK_SEND_TS
        _LAST_TASK_SEND_TS = _cd_time.monotonic()
# === BOTH_1S_COOLDOWN_END ===

async def _pace_wait_and_mark(source: str, min_gap: float = 1.0):
    now = _pace_time.time()
    last_ts = 0.0
    try:
        if _PACE_FILE.exists(): last_ts = float(_pace_json.loads(_PACE_FILE.read_text(encoding="utf-8")).get("last_ts") or 0.0)
    except Exception: last_ts = 0.0
    wait_sec = min_gap - (now - last_ts)
    if wait_sec > 0: await asyncio.sleep(wait_sec)
    try: _PACE_FILE.write_text(_pace_json.dumps({"last_ts": _pace_time.time(), "source": source}), encoding="utf-8")
    except Exception: pass

async def main():
    _bind_demo_loop()
    if not API_ID or not API_HASH:
        raise RuntimeError("Set TG_API_ID and TG_API_HASH in relay/.env")

    client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
    await client.start()
    me = await client.get_me()
    print(f"[TG] Logged in as {me.first_name} (id={me.id})")

    try:
        async with pw_lock:
            page = await get_hedging_page()
            await ensure_7d_dates(page)
    except Exception as e:
        print(f"[WARN] Initial setup issue (browser kept open): {e}")

    @client.on(events.NewMessage())
    async def handler(event):
        text = ""
        try:
            _chat = await event.get_chat()
            _title = (getattr(_chat, "title") or "").strip()
            _norm_title = _title.replace("(", "（").replace(")", "）")
            _blocked_titles = (
                "Demo_Client_Service_Group",
                "Demo_Platform_Service_Group",
                "Demo_Client_NH_Group",
                "Demo_Support_Group",
            )
            if any(k in _title or k in _norm_title for k in _blocked_titles):
                print(f"[SKIP_GROUP] Ignored group: {_title}", flush=True)
                return
        except Exception:
            pass

        text = (getattr(event, "raw_text") or "").strip()
        if not text:
            return
        if any(k in text for k in ('订单明细', '开牌结果', '开奖结果', '开奖记录', '派彩详情', '派彩结果', '明细', '余额', '关注', '窗口禁言', '洗牌', '截图', '维护', '进不去', '打不开')):
            print(f"[SKIP_DEMO_KW] text={text[:40]!r}", flush=True)
            return
        _sid = getattr(event, "sender_id", None)
        _self_id = getattr(me, "id", None) or 0
        if getattr(event, "out", False) or (_sid is not None and _sid == _self_id):
            print(f"[SKIP_SELF_MSG] chat={event.chat_id} sender={_sid} text={text!r}", flush=True)
            return
        _cw_ids = set(WORKMATE_IDS or set())
        _cw_names = {str(x).strip().lstrip("@").lower() for x in (globals().get("_V42_CW_UNAMES") or set())}
        _uname = ""
        try:
            _snd = getattr(event, "sender", None)
            if _snd is None and callable(getattr(event, "get_sender", None)):
                _snd = await event.get_sender()
            _uname = (getattr(_snd, "username") or "").strip().lstrip("@").lower()
        except Exception:
            _uname = ""
        if (_sid is not None and _sid in _cw_ids) or (_uname and _uname in _cw_names):
            print(f"[SKIP_CW_MSG] chat={event.chat_id} sender={_sid} user={_uname} text={text!r}", flush=True)
            return
        print(f"[MSG] chat={event.chat_id} group={event.is_group} text={text!r}")
        if text.startswith(("稍等", "demoplat 经查询，暂无平衡记录，订单正常", "经查询，暂无平衡记录，订单正常", "有互核")):
            return

        _low_msg = (raw_text if "raw_text" in locals() else (txt if "txt" in locals() else (text if "text" in locals() else ""))).lower()
        _has_platform = bool(re.search(r"(?<![a-z0-9_])(?:demoplat|c01|c02|c15)(?![a-z0-9_])", _low_msg))
        _has_normal_or_acct = bool(re.search(r"(?:是否正常|正常|异常|互核|待结算|赠送轮次|输赢|盈亏|流水|订单|投注|下注|查询|核查|查下|查一?下|看一?下|\b[a-z]{2,6}\d{3,}\b)", _low_msg))
        if not (_has_platform and _has_normal_or_acct):
            print("[SKIP] Not demoplat/c01|c02/c15 + query keyword", flush=True)
            return

        acct = extract_username(text, locals().get('_title', ''))
        if not acct:
            print("[SKIP] Could not extract username")
            return

        if not await _unified_1s_coworker_gate(client, event, send_wait=False): return
        if not await _demo_wait_and_guard_prev1(client, event): return
        await _get_demo_queue().put((client, event, acct))

    asyncio.create_task(_queue_worker_loop(_process_demo_queue_item))
    print("DEMO_CHECK_RUNNING")
    await client.run_until_disconnected()


# === UNCONDITIONAL_KEEP_ACCT_V11 ===
import re as _re_ua11
import time as _time_ua11

_UA11_ACCT_RE = _re_ua11.compile(
    r"(?i)(?<![a-zA-Z0-9_])(?:c01|c02|c06|c04|c08|c03|c02|c16|c05|c10|c07|c09)(?:100|0?[1-9]|[1-9][0-9])[a-zA-Z0-9_]*(?![a-zA-Z0-9_])"
)
_UA11_STATE = {"acct":  "ts": 0.0, "recent_sent": {}}

def _ua11_extract_acct(txt):
    m = _UA11_ACCT_RE.search(str(txt or ""))
    return m.group(0).strip() if m else ""

def _ua11_remember_acct(txt):
    acc = _ua11_extract_acct(txt)
    if acc:
        _UA11_STATE["acct"] = acc
        _UA11_STATE["ts"] = _time_ua11.time()
    return acc

def _ua11_should_skip_msg(txt):
    s = (txt or "").strip()
    if not s or s == "1":
        return True
    if len(s) <= 30 and any(k in s for k in ("请稍等", "稍等一下", "稍等", "核实中", "查询中")):
        return True
    return False

def _ua11_install(client):
    from telethon import events as _ev_ua11

    if not getattr(client, "_ua11_in_hooked", False):
        @client.on(_ev_ua11.NewMessage(incoming=True))
        async def _ua11_on_in(ev):
            try:
                raw = getattr(ev, "raw_text", None) or getattr(getattr(ev, "message", None), "message") or ""
                _ua11_remember_acct(raw)
            except Exception:
                pass
        client._ua11_in_hooked = True

    if not getattr(client, "_ua11_out_hooked", False):
        orig_send = client.send_message

        async def _ua11_send(entity, message= *args, **kwargs):
            if isinstance(message, str):
                s = message.strip()
                if not _ua11_should_skip_msg(s):
                    now = _time_ua11.time()
                    # 清理过期去重记录
                    for k_old, ts_old in list(_UA11_STATE["recent_sent"].items()):
                        if now - ts_old > 5.0:
                            _UA11_STATE["recent_sent"].pop(k_old, None)

                    # 若当前消息自带账号，先刷新记忆
                    own_acc = _ua11_remember_acct(s)
                    last_acc = _UA11_STATE.get("acct") or ""
                    last_ts = _UA11_STATE.get("ts") or 0.0

                    # 只要近期（300秒内）有客户发过会员账号，且当前发出的文本没有带任何账号，就补上
                    if not own_acc and last_acc and (now - last_ts) <= 300.0:
                        # 避免把纯回复/客户群回传误加账号：仅当目标不是客户群时补全
                        is_cust_grp = False
                        try:
                            chat_obj = await client.get_entity(entity)
                            title = getattr(chat_obj, "title") or ""
                            grp_re = globals().get("GROUP_CODE_RE")
                            if grp_re and grp_re.search(title):
                                is_cust_grp = True
                        except Exception:
                            pass

                        if not is_cust_grp:
                            message = f"{last_acc} {s}"
                            s = message.strip()
                            print(f"[UA11][FORCE_ACCT] acct={last_acc} -> {s[:70]}", flush=True)

                    # 若5秒内刚发过带账号的同段文字，拦截紧随其后的无账号纯文字重复发送
                    dedup_key = (str(entity), s[-24:])
                    if dedup_key in _UA11_STATE["recent_sent"] and not own_acc:
                        print(f"[UA11][DROP_PLAIN_DUP] {s[:40]}", flush=True)
                        return None
                    _UA11_STATE["recent_sent"][dedup_key] = now

            return await orig_send(entity, message, *args, **kwargs)

        client.send_message = _ua11_send
        client._ua11_out_hooked = True

for _obj in list(globals().values()):
    if hasattr(_obj, "send_message") and hasattr(_obj, "get_entity"):
        try:
            _ua11_install(_obj)
        except Exception:
            pass
# === /UNCONDITIONAL_KEEP_ACCT_V11 ===
# === CLEAN_UNIFIED_ACCT_RULE ===
import re as _re_cu, functools as _ft_cu
_CU_PREFIXES = ("c01|c02", "c05", "c06", "c04", "c11", "c12", "c07", "c03|c02", "c08", "c10", "c09")
_CU_ALT = "|".join(_CU_PREFIXES)
_CU_EXTRACT_RE = _re_cu.compile(rf"(?<![a-z0-9_])(?:{_CU_ALT})(?:0[1-9]|[1-9][0-9]|100)[0-9]*(?![a-z0-9_])", _re_cu.I)
_CU_EXACT_RE = _re_cu.compile(rf"^(?:{_CU_ALT})(?:0[1-9]|[1-9][0-9]|100)[0-9]*$", _re_cu.I)
_CU_KEEP = {"v_demo_02", "v_demo_02", "v_demo_02", "v_demo_01", "v_demo_19", "v_demo_11", *_CU_PREFIXES}
_CU_BAD_RE = _re_cu.compile(r"(?<![a-z0-9_])(?:[a-z]{1,12}[0-9]{2,15}|[0-9]{5,15}|[a-z]+[0-9]+[a-z0-9]*)(?![a-z0-9_])", _re_cu.I)
def _cu_extract(text: str) -> str:
    s = text or ''
    for line in s.splitlines():
        if any(k in line for k in ("三方平台账户", "三方账号", "平台账号", "会员账号", "会员帐号", "账号")):
            m = _CU_EXTRACT_RE.search(line)
            if m:
                return m.group(0).lower()
    m_any = _CU_EXTRACT_RE.search(s)
    return m_any.group(0).lower() if m_any else ""
def _cu_filter_lines(text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        return text
    kept = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if any(m.group(0).lower() not in _CU_KEEP and not _CU_EXACT_RE.match(m.group(0)) for m in _CU_BAD_RE.finditer(line)):
            continue
        kept.append(line)
    return "\n".join(kept).strip()
if "extract_username" in globals():
    _orig_cu_ext = extract_username
    def extract_username(text: str, chat_title: str = "") -> str:
        hit = _cu_extract(text)
        return hit if hit else _orig_cu_ext(text, chat_title)
for _, _cu_obj in list(globals().items()):
    _cu_cls = _cu_obj if isinstance(_cu_obj, type) and hasattr(_cu_obj, "send_message") else getattr(_cu_obj, "__class__", None)
    if _cu_cls and hasattr(_cu_cls, "send_message") and not getattr(_cu_cls, "_cu_done", False):
        _orig_cu_send = _cu_cls.send_message
        @_ft_cu.wraps(_orig_cu_send)
        async def send_message(self, entity, message= *args, **kwargs):
            if isinstance(message, str) and message.strip():
                cleaned = _cu_filter_lines(message)
                if _CU_BAD_RE.search(message) and not cleaned:
                    return None
                if cleaned:
                    message = cleaned
            return await _orig_cu_send(self, entity, message=message, *args, **kwargs)
        _cu_cls.send_message = send_message
        _cu_cls._cu_done = True

if __name__ == "__main__":
    asyncio.run(main())

# === ADD_PREFIX_YC ===
_EXTRA_ACCT_PREFIXES = ("c01","c15","c06","c04","c08","c03","c16","c05","c10","c07","c02","c09")

# === DEMO_V40 ===
def _c40_txt(t):
    if not isinstance(t, str): return t
    s = t.strip()
    if not s or s.startswith("[Demoplat]"): return t
    if any(k in s for k in ("平衡记录","订单正常","订单异常","互核","派彩","输赢","投注")): return "[Demoplat] " + s
    return t
_o_cps40 = globals().get("send_message")
if callable(_o_cps40) and not getattr(_o_cps40, "_40c", False):
    async def send_message(entity, message= *args, **kwargs):
        if isinstance(message, str): message = _c40_txt(message)
        return await _o_cps40(entity, message, *args, **kwargs)
    send_message._40c = True
# === /DEMO_V40 ===

# === STRICT_LATEST_CW_BOUNDARY_V42 ===
_V42_CW_UNAMES = {
    "demo_staff_07", "demo_staff_09", "demo_staff_03", "demo_staff_08", "demo_staff_10",
    "demo_staff_05", "demo_staff_11", "demo_staff_01", "demo_staff_12",
    "demo_staff_04", "demo_staff_02", "demo_staff_06", "demo_staff_06"
}

async def _v42_get_uname(client, msg):
    if msg is None:
        return ""
    norm = lambda x: (x or "").strip().lstrip("@").lower()
    try:
        sd = getattr(msg, "sender", None)
        if sd is None and callable(getattr(msg, "get_sender", None)):
            sd = await msg.get_sender()
        if sd is not None:
            u = norm(getattr(sd, "username"))
            if u:
                return u
            for it in (getattr(sd, "usernames", None) or []):
                c = norm(getattr(it, "username", it))
                if c:
                    return c
    except Exception:
        pass
    try:
        sid = getattr(msg, "sender_id", None)
        if sid and client is not None and callable(getattr(client, "get_entity", None)):
            ent = await client.get_entity(sid)
            u = norm(getattr(ent, "username"))
            if u:
                return u
    except Exception:
        pass
    return ""

async def _v42_is_cw_msg(client, msg):
    if msg is None or getattr(msg, "out", False):
        return False
    u = await _v42_get_uname(client, msg)
    return bool(u and u in _V42_CW_UNAMES), u

async def _v42_should_block_by_cw(client, cid, ref_msg_id=0):
    """
    返回 (True, reason) 表示同事已接手，机器人绝不发 1 / 稍等 / 回传：
    1) 群里最新一条非自己消息是同事发的；
    2) 或 ref_msg_id 之后出现过同事消息（ref_msg_id <= 最新同事消息 ID）。
    只有当目标消息 ID 严格大于最新同事消息 ID（即“同事回复之后的新消息”）才返回 False。
    """
    if client is None or cid is None or not hasattr(client, "iter_messages"):
        return False
    try:
        latest_in_checked = False
        latest_cw_id = 0
        latest_cw_u = ""
        async for m in client.iter_messages(cid, limit=12):
            if getattr(m, "out", False):
                continue
            mid = getattr(m, "id", 0) or 0
            is_cw, u = await _v42_is_cw_msg(client, m)
            if not latest_in_checked:
                latest_in_checked = True
                if is_cw and (not ref_msg_id or mid >= ref_msg_id):
                    return True, f"latest_is_cw:{u}(mid={mid})"
            if is_cw and mid > latest_cw_id:
                latest_cw_id = mid
                latest_cw_u = u
        if latest_cw_id > 0:
            if not ref_msg_id or ref_msg_id <= latest_cw_id:
                return True, f"cw_after_target:{latest_cw_u}(cw_mid={latest_cw_id},ref={ref_msg_id})"
    except Exception:
        pass
    return False

def _v42_install_guards(client):
    if client is None or getattr(client, "_v42_guarded", False):
        return
    orig_sm = client.send_message
    async def _v42_sm(entity, message= *args, **kwargs):
        if isinstance(message, str):
            s = message.strip()
            if s == "1" or "稍等" in s or "核实" in s:
                cid = getattr(entity, "id", entity)
                rep_to = kwargs.get("reply_to")
                ref_id = rep_to if isinstance(rep_to, int) else (getattr(rep_to, "reply_to_msg_id", 0) or 0)
                blk, rsn = await _v42_should_block_by_cw(client, cid, ref_id)
                if blk:
                    print(f"[V42][BLOCK_SEND] chat={cid} text={s[:15]!r} reason={rsn}", flush=True)
                    return None
        return await orig_sm(entity, message, *args, **kwargs)
    client.send_message = _v42_sm
    client._v42_guarded = True

_orig_meq_v42 = globals().get("_meq_attach")
if callable(_orig_meq_v42) and not getattr(_orig_meq_v42, "_v42_w", False):
    async def _meq_attach(client, vendor_ids, pending_relays, prefixes, dry_run):
        _v42_install_guards(client)
        return await _orig_meq_v42(client, vendor_ids, pending_relays, prefixes, dry_run)
    _meq_attach._v42_w = True
    globals()["_meq_attach"] = _meq_attach

_orig_tao_send_v42 = globals().get("_tao_send_relay")
if callable(_orig_tao_send_v42) and not getattr(_orig_tao_send_v42, "_v42_w", False):
    async def _tao_send_relay(client, tcid, tmid, tok, off, clean_txt, target_msg, t_has_media, *args, **kwargs):
        _v42_install_guards(client)
        vcid = getattr(target_msg, "chat_id", None) if target_msg is not None else None
        vmid = getattr(target_msg, "id", 0) or 0 if target_msg is not None else 0
        is_cw, u = await _v42_is_cw_msg(client, target_msg)
        if is_cw:
            print(f"[V42][BLOCK_RELAY_CW_MSG] chat={vcid} acct={tok} uname={u}", flush=True)
            return False
        if vcid is not None:
            blk, rsn = await _v42_should_block_by_cw(client, vcid, vmid)
            if blk:
                print(f"[V42][BLOCK_RELAY_VENDOR_CW] chat={vcid} acct={tok} reason={rsn}", flush=True)
                return False
        if tcid is not None:
            blk_c, rsn_c = await _v42_should_block_by_cw(client, tcid, tmid or 0)
            if blk_c:
                print(f"[V42][BLOCK_RELAY_CUST_CW] chat={tcid} acct={tok} reason={rsn_c}", flush=True)
                return False
        return await _orig_tao_send_v42(client, tcid, tmid, tok, off, clean_txt, target_msg, t_has_media, *args, **kwargs)
    _tao_send_relay._v42_w = True
    globals()["_tao_send_relay"] = _tao_send_relay

_orig_d14_send_v42 = globals().get("_d14_send_quoted")
if callable(_orig_d14_send_v42) and not getattr(_orig_d14_send_v42, "_v42_w", False):
    async def _d14_send_quoted(client, tcid, tmid, tok, off, txt_body, raw_msg):
        _v42_install_guards(client)
        vcid = getattr(raw_msg, "chat_id", None) if raw_msg is not None else None
        vmid = getattr(raw_msg, "id", 0) or 0 if raw_msg is not None else 0
        is_cw, u = await _v42_is_cw_msg(client, raw_msg)
        if is_cw:
            print(f"[V42][BLOCK_D14_CW_MSG] chat={vcid} acct={tok} uname={u}", flush=True)
            return False
        if vcid is not None:
            blk, rsn = await _v42_should_block_by_cw(client, vcid, vmid)
            if blk:
                print(f"[V42][BLOCK_D14_VENDOR_CW] chat={vcid} acct={tok} reason={rsn}", flush=True)
                return False
        return await _orig_d14_send_v42(client, tcid, tmid, tok, off, txt_body, raw_msg)
    _d14_send_quoted._v42_w = True
    globals()["_d14_send_quoted"] = _d14_send_quoted
# === /STRICT_LATEST_CW_BOUNDARY_V42 ===
