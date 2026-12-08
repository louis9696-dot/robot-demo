_relaying_client_chats: set[int] = set()

import fallback_lookup
import asyncio
import sys as _sys_ccg
if '/path/to/robot_v2_demo' not in _sys_ccg.path:
    _sys_ccg.path.insert(0, '/path/to/robot_v2_demo')
from cross_chat_guard import watch_other_chat_and_recall as _ccg_watch, is_cross_task_stopped as _ccg_stopped
import json
import os
import time
from pathlib import Path
from typing import List, Set, Tuple

from telethon import TelegramClient, events

from relay_rules import NewRelayRules, RouteEntry

ROUTES_JSON_PATH = os.environ.get("TG_ROUTES_JSON", "/path/to/robot_v2_demo/relay/routes.json")
from pathlib import Path as _P
_v2_env = _P(__file__).resolve().parent / ".env"
if _v2_env.exists():
    for _line in _v2_env.read_text(encoding="utf-8").splitlines():
        if "=" in _line and not _line.lstrip().startswith("#"):
            _k, _v = _line.split("=", 1)
            os.environ[_k.strip()] = _v.strip().strip("\"'").strip("\"'")
API_ID = int(os.environ.get("TG_API_ID") or os.environ.get("API_ID") or 0)
API_HASH = os.environ.get("TG_API_HASH") or os.environ.get("API_HASH") or ""
SESSION_NAME = os.environ.get("RELAY_SESSION_NAME") or "/path/to/robot_v2_demo/relay/demo_session"


_recent_acct_relay_target: dict[tuple[int, str], dict] = {}
_acct_cache_file = Path(__file__).resolve().parent / "_recent_acct_relay_target.json"
try:
    if _acct_cache_file.exists():
        import json as _json
        from types import SimpleNamespace
        _raw_cache = _json.loads(_acct_cache_file.read_text(encoding="utf-8")) or []
        for _item in _raw_cache[-60:]:
            _vc = int(_item.get("vendor_chat_id"))
            _sa = str(_item.get("acct") or "").lower().strip()
            _cc = _item.get("client_chat_id")
            _cm = _item.get("client_msg_id")
            if _sa and _cc is not None:
                _fake_rec = SimpleNamespace(
                    client_chat_id=int(_cc),
                    client_msg_id=int(_cm) if _cm is not None else None,
                    accounts=[_sa],
                    raw_text=str(_item.get("raw_text") or ""),
                )
                _recent_acct_relay_target[(_vc, _sa)] = {
                    "rec": _fake_rec,
                    "last_raw": str(_item.get("last_raw") or ""),
                    "last_out": str(_item.get("last_out") or ""),
                }
except Exception as _e:
    print(f"[WARN] load _recent_acct_relay_target cache failed: {_e}", flush=True)


def _is_forward_handoff_reply(t: str) -> bool:
    s = (t or "").strip()
    if not s:
        return False
    handoff_phrases = (
        "已转交相关团队处理",
        "已转交相关部门协助处理",
        "已转交相关部门处理",
        "已转交相关人员处理",
        "转交相关团队",
        "转交相关部门",
        "已提交至相关部门",
        "提交给相关人员",
    )
    if any(k in s for k in handoff_phrases):
        return True
    if "已转交" in s and ("处理" in s or "团队" in s or "部门" in s or "人员" in s):
        return True
    return False


def load_routes_and_coworkers(
    json_path: str,
    chat_title_to_id: dict[str, int],
) -> Tuple[List[RouteEntry], Set[int], Set[str], float]:
    raw = json.loads(Path(json_path).read_text(encoding="utf-8"))

    coworker_ids: Set[int] = set()
    coworker_usernames: Set[str] = set()
    wait_seconds = float(raw.get("wait_seconds", 1.5)) if isinstance(raw, dict) else 1.5

    if isinstance(raw, dict):
        for k in ("coworker_ids", "teammate_ids"):
            for uid in raw.get(k, []) or []:
                try:
                    coworker_ids.add(int(uid))
                except (TypeError, ValueError):
                    pass
        for k in ("coworker_usernames", "teammate_usernames"):
            for uname in raw.get(k, []) or []:
                u = str(uname).strip().lstrip("@").lower()
                if u:
                    coworker_usernames.add(u)

    raw_routes = raw.get("routes", []) if isinstance(raw, dict) else []
    entries: List[RouteEntry] = []

    for idx, item in enumerate(raw_routes):
        if not isinstance(item, dict):
            continue
        vgroup = str(item.get("vendor_group") or item.get("vendor_chat_title") or "").strip()
        kws = [str(k).strip() for k in (item.get("keywords") or item.get("aliases") or []) if str(k).strip()]
        if not vgroup or not kws:
            continue

        chat_id = item.get("vendor_chat_id") or item.get("target_chat_id") or item.get("chat_id")
        if chat_id is None:
            chat_id = chat_title_to_id.get(vgroup)
        if chat_id is None:
            v_low = vgroup.lower()
            for title, did in chat_title_to_id.items():
                if v_low in title.lower() or title.lower() in v_low:
                    chat_id = did
                    break
        if chat_id is None:
            for kw in kws:
                k_low = kw.lower()
                if len(k_low) >= 2:
                    for title, did in chat_title_to_id.items():
                        if k_low in title.lower():
                            chat_id = did
                            break
                if chat_id is not None:
                    break
        if chat_id is None:
            print(f"[WARN] 未匹配到三方群: {vgroup} (kws={kws})", flush=True)
            continue

        canonical = str(item.get("canonical") or kws[0]).strip().lower()
        display = str(item.get("display") or kws[0]).strip()
        entries.append(
            RouteEntry(
                canonical=f"{canonical}_{idx}",
                display=display,
                vendor_chat_id=int(chat_id),
                vendor_chat_title=vgroup,
                aliases=kws,
                account_only=bool(item.get("account_only", False)),
            )
        )

    return entries, coworker_ids, coworker_usernames, wait_seconds


import asyncio as _asyncio
import time as _time

def install_global_send_pace(client, min_interval: float = 1.5):
    if getattr(client, "_global_send_pace_installed", False):
        return client
    client._global_send_pace_installed = True
    client._send_pace_lock = None
    client._send_pace_loop = None
    client._last_send_ts = 0.0

    def _get_lock():
        loop = _asyncio.get_running_loop()
        if client._send_pace_lock is None or client._send_pace_loop is not loop:
            client._send_pace_lock = _asyncio.Lock()
            client._send_pace_loop = loop
        return client._send_pace_lock

    async def _pace_wait():
        lock = _get_lock()
        async with lock:
            cur = _time.monotonic()
            elapsed = cur - client._last_send_ts
            if elapsed < min_interval:
                await _asyncio.sleep(min_interval - elapsed)
            client._last_send_ts = _time.monotonic()

    orig_send_message = client.send_message
    orig_send_file = getattr(client, "send_file", None)

    async def paced_send_message(entity, *args, **kwargs):
        await _pace_wait()
        return await orig_send_message(entity, *args, **kwargs)

    client.send_message = paced_send_message

    if callable(orig_send_file):
        async def paced_send_file(entity, *args, **kwargs):
            await _pace_wait()
            return await orig_send_file(entity, *args, **kwargs)
        client.send_file = paced_send_file

    return client


import json as _pace_json, time as _pace_time
_PACE_FILE = Path("/tmp/robot_v2_send_pace.json")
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

async def main() -> None:
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    install_global_send_pace(client, 1.5)
    await client.start()

    me = await client.get_me()
    my_user_id = int(me.id)

    chat_title_to_id: dict[str, int] = {}
    chat_id_to_title: dict[int, str] = {}
    async for dialog in client.iter_dialogs(limit=1000):
        title = (getattr(dialog, "name") or "").strip()
        if title:
            chat_title_to_id[title] = int(dialog.id)
            chat_id_to_title[int(dialog.id)] = title

    routes, coworker_ids, coworker_usernames, wait_seconds = load_routes_and_coworkers(
        ROUTES_JSON_PATH,
        chat_title_to_id=chat_title_to_id,
    )
    for uname in sorted(coworker_usernames):
        try:
            ent = await client.get_entity(uname)
            if getattr(ent, "id", None):
                coworker_ids.add(int(ent.id))
        except Exception as e:
            print(f"[WARN] resolve coworker username={uname!r} failed: {e!r}", flush=True)
    print(f"[INIT_CW] resolved coworker_ids={len(coworker_ids)} coworker_usernames={len(coworker_usernames)}", flush=True)
    rules = NewRelayRules(
        routes=routes,
        coworker_ids=coworker_ids,
        my_user_id=my_user_id,
        coworker_usernames=coworker_usernames,
    )
    rules.wait_merge_window = max(wait_seconds, 2.0)
    vendor_chat_ids = {r.vendor_chat_id for r in routes}
    _vendor_pending_batches: dict[int, list[tuple]] = {}
    _vendor_batch_tasks: dict[int, asyncio.Task] = {}
    _vendor_last_event_ts: dict[int, float] = {}
    _vendor_turn_locks: dict[int, asyncio.Lock] = {}
    _vendor_sleep_until: dict[int, float] = {}
    _vendor_wave_start: dict[int, float] = {}
    _vendor_recent_ts: dict[int, list[float]] = {}
    _VENDOR_BURST_WINDOW_SEC = 3.0
    _VENDOR_BURST_MAX_MSGS = 3
    _VENDOR_WAVE_WINDOW_SEC = 0.5
    _vendor_active_flush: dict[int, asyncio.Task] = {}
    _sent_one_msg_ids: dict[int, set[int]] = {}
    _sent_client_relays: set[tuple[int, int | None, str]] = set()
    _sent_one_batch_anchors: dict[int, set[int]] = {}
    _sent_client_text_keys: set[tuple[int, str]] = set()
    _coworker_taken_over_clients: set[int] = set()

    @client.on(events.NewMessage(incoming=True))
    async def on_new_message(event):
        sender_id = event.sender_id
        chat_id = event.chat_id
        if chat_id is None:
            return
        text = event.raw_text or ""
        if any(k in text for k in ("维护", "进不去", "打不开")):
            return
        await asyncio.sleep(0.5)

        # 同事发消息硬拦截：禁止回 1 / 禁止回稍等 / 禁止 reply 同事消息
        sender_obj = getattr(event, "sender", None)
        if sender_obj is None and sender_id is not None:
            try:
                sender_obj = await event.get_sender()
            except Exception:
                sender_obj = None
        sender_username = getattr(sender_obj, "username", None) if sender_obj is not None else None
        try:
            if rules.is_coworker(sender_id, sender_username):
                return
        except TypeError:
            if rules.is_coworker(sender_id):
                return

        # 三方群收到消息：仅当“回复”我或同事的消息时才触发回 1 与转发客户群
        if chat_id in vendor_chat_ids:
            if text.strip() == "1":
                return
            if not event.is_reply:
                return
            replied_msg = await event.get_reply_message()
            if not replied_msg or replied_msg.sender_id is None:
                return
            rep_sender_obj = getattr(replied_msg, "sender", None)
            rep_sender_username = getattr(rep_sender_obj, "username", None) if rep_sender_obj is not None else None
            is_me_or_coworker = (
                replied_msg.sender_id == rules.my_user_id
                or rules.is_coworker(replied_msg.sender_id, rep_sender_username)
            )
            if not is_me_or_coworker:
                return
            if replied_msg.sender_id != rules.my_user_id and rules.is_coworker(replied_msg.sender_id, rep_sender_username):
                if getattr(replied_msg, "is_reply", False):
                    try:
                        cw_rep = await replied_msg.get_reply_message()
                        if cw_rep and cw_rep.sender_id is not None and rules.is_coworker(cw_rep.sender_id):
                            return
                    except Exception:
                        pass

            if hasattr(rules, "is_pure_wait_reply") and rules.is_pure_wait_reply(text):
                return
            if _is_forward_handoff_reply(text):
                print(f"[SKIP_HANDOFF] vendor_chat={chat_id} text={text!r}", flush=True)
                return
            ignore_preview, _ = rules.filter_vendor_reply(text)
            if ignore_preview and not getattr(event, "media", None):
                return

            _now_m = time.monotonic()
            _ts_list = [
                t for t in _vendor_recent_ts.get(chat_id, [])
                if (_now_m - t) <= _VENDOR_BURST_WINDOW_SEC
            ]
            _ts_list.append(_now_m)
            _vendor_recent_ts[chat_id] = _ts_list

            _wave_start = _vendor_wave_start.get(chat_id)
            _in_sleep_window = len(_ts_list) > _VENDOR_BURST_MAX_MSGS

            if _in_sleep_window and _wave_start is not None and (_now_m - _wave_start) > _VENDOR_WAVE_WINDOW_SEC:
                return

            if _wave_start is None or not _in_sleep_window:
                _vendor_wave_start[chat_id] = _now_m

            batch = _vendor_pending_batches.setdefault(chat_id, [])
            batch.append((event, replied_msg))
            _vendor_last_event_ts[chat_id] = _now_m




            async def _flush_vendor_batch(v_chat_id: int) -> None:
                lock = _vendor_turn_locks.setdefault(v_chat_id, asyncio.Lock())
                async with lock:
                    _vendor_sleep_until[v_chat_id] = time.monotonic() + 2.5
                    try:
                        while True:
                            now_m = time.monotonic()
                            rem = _vendor_sleep_until.get(v_chat_id, now_m) - now_m
                            if rem <= 0:
                                break
                            await asyncio.sleep(rem)

                        items = _vendor_pending_batches.get(v_chat_id, [])
                        if not items:
                            return

                        max_ev_id = max(getattr(ev, "id", 0) or 0 for ev, _ in items)

                        async def _coworker_already_sent_one() -> bool:
                            try:
                                me = await client.get_me()
                                me_id = getattr(me, "id", None)
                            except Exception:
                                me_id = None
                            try:
                                latest_msgs = await client.get_messages(v_chat_id, limit=1)
                                for pm in (latest_msgs or []):
                                    pm_id = getattr(pm, "id", 0) or 0
                                    if me_id is not None and pm.sender_id == me_id:
                                        return False
                                    p_sender = getattr(pm, "sender", None)
                                    p_uname = getattr(p_sender, "username", None) if p_sender is not None else None
                                    if rules.is_coworker(pm.sender_id, p_uname):
                                        print(f"[DBG_PREV_CW] vendor_chat={v_chat_id} latest_id={pm_id} cur_id={max_ev_id} sender_id={pm.sender_id} uname={p_uname} text={(pm.raw_text or '').strip()!r}", flush=True)
                                        return True
                                    return False
                            except Exception:
                                pass
                            return False
                        await asyncio.sleep(2.5)
                        _cw_sent_one = await _coworker_already_sent_one()
                        _seen_one = _sent_one_msg_ids.setdefault(v_chat_id, set())
                        _ev_ids = [getattr(ev, "id", 0) or 0 for ev, _ in items if (getattr(ev, "id", 0) or 0) > 0]
                        _batch_min_id = min(_ev_ids) if _ev_ids else max_ev_id
                        _seen_batch = _sent_one_batch_anchors.setdefault(v_chat_id, set())
                        if _ccg_stopped(v_chat_id, max_ev_id) or any(_ccg_stopped(getattr(m, 'chat_id', None), getattr(m, 'id', None)) for m, _ in items):
                            print(f'[ABORT_DISPATCH_CROSS] vendor_chat={v_chat_id} client_chat={chat_id}', flush=True)
                            return
                        one_msg = None
                        if _cw_sent_one:
                            print(f"[SKIP_1_CW_AFTER_WAIT] vendor_chat={v_chat_id} coworker sent 1 during 2.5s wait (skip relay)", flush=True)
                            return
                        elif (max_ev_id and max_ev_id in _seen_one) or (_batch_min_id and _batch_min_id in _seen_batch):
                            print(f"[SKIP_DUP_ONE_ID] vendor_chat={v_chat_id} max_ev_id={max_ev_id}", flush=True)
                        else:
                            await _pace_wait_and_mark("relay", 1.0)
                            one_msg = await client.send_message(v_chat_id, "1")
                            _src_client_chat_id = getattr(items[0][0], "chat_id", None) if items else None
                            if _src_client_chat_id and await _ccg_watch(client, v_chat_id, _src_client_chat_id, max_ev_id, one_msg, rules.is_coworker, getattr(rules, "coworker_ids", None), delay=1.8):
                                print(f"[CROSS_RECALL_1] send_chat={v_chat_id} check_chat={_src_client_chat_id} msg_id={getattr(one_msg, 'id', None)}", flush=True)
                                return
                            if max_ev_id:
                                _seen_one.add(max_ev_id)
                            if _batch_min_id:
                                _seen_batch.add(_batch_min_id)
                        t0 = time.monotonic()
                        vendor_title = chat_id_to_title.get(v_chat_id)
                        if not vendor_title:
                            chat_obj = await items[0][0].get_chat()
                            vendor_title = (getattr(chat_obj, "title") or "").strip()

                        processed_ids: set[int] = set()
                        while True:
                            current_items = list(_vendor_pending_batches.get(v_chat_id, []))
                            pending = [
                                (m, r_msg) for m, r_msg in current_items
                                if getattr(m, "id", None) not in processed_ids
                            ]
                            if not pending:
                                break
                            sent_any = False
                            _batch_relayed_msg_ids: set[tuple[int, int | None]] = set()
                            for m, r_msg in reversed(pending):
                                if getattr(m, "id", None) is not None:
                                    processed_ids.add(m.id)
                                replied_rec = rules.sent_to_vendor.get((v_chat_id, getattr(r_msg, "id", None))) if r_msg is not None else None
                                if replied_rec is not None:
                                    _rt_chat = next((rt for rt in (getattr(rules, "routes", None) or []) if getattr(rt, "vendor_chat_id", None) == v_chat_id), None)
                                    _exp_v = str(getattr(_rt_chat, "canonical") or "").lower().rsplit("_", 1)[0]
                                    _rec_vs = {str(v).lower().rsplit("_", 1)[0] for v in (getattr(replied_rec, "matched_vendors", None) or []) if v}
                                    if _exp_v and _rec_vs and (_exp_v not in _rec_vs):
                                        replied_rec = None
                                orig_m_text = (getattr(r_msg, "raw_text") or "") if r_msg is not None else ""
                                m_text = m.raw_text or ""
                                rec = rules.find_strict_client_record(
                                    v_chat_id,
                                    vendor_title,
                                    m_text,
                                    orig_text=orig_m_text,
                                    fallback_rec=replied_rec,
                                )
                                _strict_vkeys = rules._extract_vendor_keys_from_text(" ".join(x for x in (vendor_title or  m_text or  orig_m_text or "") if x))
                                if rec is None:
                                    rec = rules.match_client_record(
                                        v_chat_id,
                                        vendor_title,
                                        m_text,
                                        fallback_rec=replied_rec,
                                        orig_text=orig_m_text,
                                    )
                                if rec is None:
                                    rec = await fallback_lookup.find_client_rec(
                                        client, rules,
                                        vendor_chat_id=v_chat_id,
                                        vendor_title=vendor_title,
                                        vendor_chat_ids=vendor_chat_ids,
                                        my_id=getattr(me, "id", None),
                                        reply_text=m_text,
                                        orig_text=orig_m_text,
                                    )
                                if rec is None:
                                    _cand_accts = [a.lower().strip() for a in (rules.extract_accounts(" ".join(x for x in (m_text or  orig_m_text or "") if x)) or []) if a]
                                    _cand_fp = f"{(m_text or '').strip()}||{(orig_m_text or '').strip()}"
                                    _hit_entry = None
                                    for _ca in _cand_accts:
                                        _rt = _recent_acct_relay_target.get((v_chat_id, _ca))
                                        if _rt and _rt.get("last_raw") != _cand_fp:
                                            _hit_entry = _rt
                                            break
                                    if _hit_entry is None:
                                        for (_vc_k, _sa_k), _rt in reversed(list(_recent_acct_relay_target.items())):
                                            if _vc_k == v_chat_id and _rt.get("last_raw") != _cand_fp:
                                                _hit_entry = _rt
                                                break
                                    if _hit_entry and _hit_entry.get("rec") is not None:
                                        rec = _hit_entry["rec"]
                                        print(f"[MULTI_PART_REUSE] vendor_chat={v_chat_id} acct={getattr(rec, 'accounts', None)} client_chat={getattr(rec, 'client_chat_id', None)} msg_id={getattr(rec, 'client_msg_id', None)}", flush=True)
                                _RESULT_MARKERS = ("查询已完成", "案件号", "调查结果", "未发现该玩家", "无异常投注", "提供参考", "已补分")
                                def _is_result_like_rec(r_obj) -> bool:
                                    if r_obj is None: return False
                                    rt = (getattr(r_obj, "raw_text") or "").strip()
                                    return any(k in rt for k in _RESULT_MARKERS)
                                def _is_cw_rec(r_obj) -> bool:
                                    if r_obj is None: return False
                                    if getattr(r_obj, "is_coworker", False): return True
                                    return bool(rules.is_coworker(getattr(r_obj, "sender_id", None), getattr(r_obj, "sender_username", None)))
                                if rec is not None and (_is_cw_rec(rec) or _is_result_like_rec(rec)):
                                    _c1, _c2, _c3 = getattr(rec, "client_chat_id", None), getattr(rec, "sender_id", None), getattr(rec, "sender_username", None)
                                    print(f"[SKIP_CW_REC_REROUTE] vendor_chat={v_chat_id} cw_client_chat={_c1} sender_id={_c2} user={_c3} res_like={_is_result_like_rec(rec)}", flush=True)
                                    _ca = [x.lower() for x in (rules.extract_accounts(m_text or "") or rules.extract_accounts(orig_m_text or "") or getattr(rec, "accounts", None) or []) if x]
                                    rec = None
                                    _nm = time.monotonic()
                                    _nr = [_r for _, _rl in (getattr(rules, "client_records", {}) or {}).items() for _r in (_rl or []) if (_nm - getattr(_r, "created_at", _nm)) <= 172800.0 and not _is_cw_rec(_r) and not _is_result_like_rec(_r) and getattr(_r, "client_chat_id", None) not in vendor_chat_ids and getattr(_r, "client_chat_id", None) != v_chat_id]
                                    if _ca:
                                        _as = set(_ca)
                                        _orig_vkeys = rules._extract_vendor_keys_from_text(orig_m_text or "")
                                        _orig_all_vkeys = _orig_vkeys | {x.rsplit("_", 1)[0] for x in _orig_vkeys if x}
                                        for _r in reversed(_nr):
                                            _ra = {str(z).lower() for z in (getattr(_r, "accounts", None) or []) if z}
                                            _rlw = (getattr(_r, "raw_text") or "").lower()
                                            if not ((_ra & _as) or any(z in _rlw for z in _as)):
                                                continue
                                            if _orig_all_vkeys:
                                                _rv = {str(v).lower() for v in (getattr(_r, "matched_vendors", None) or []) if v}
                                                _rvkeys = _rv | {x.rsplit("_", 1)[0] for x in _rv if x} | rules._extract_vendor_keys_from_text(_rlw)
                                                if not (_rvkeys & _orig_all_vkeys):
                                                    continue
                                            rec = _r
                                            _new_cid = getattr(rec, "client_chat_id", None)
                                            print(f"[REROUTED_TO_CLIENT_REC] vendor_chat={v_chat_id} new_client_chat={_new_cid} acct={list(_as)}", flush=True)
                                            break
                                out_text = rules.format_reply_for_client(
                                    v_chat_id,
                                    vendor_title,
                                    m_text,
                                    rec,
                                    orig_text=orig_m_text,
                                )
                                _dbg_mid = getattr(m, "id", None)
                                _dbg_rmid = getattr(r_msg, "id", None)
                                print(f"[RELAY_DBG] vendor_chat={v_chat_id} m_id={_dbg_mid} r_msg_id={_dbg_rmid} rec={rec!r} out_text={out_text!r}", flush=True)
                                is_bg_rq05 = ("VendorG-DemoVendor" in vendor_title) or ("DEMO05" in vendor_title)
                                if out_text and rec and not _is_cw_rec(rec) and rec.client_chat_id not in vendor_chat_ids and rec.client_chat_id != v_chat_id:
                                    _src_msg_id = getattr(rec, "client_msg_id", None)
                                    if _src_msg_id:
                                        try:
                                            _chk_msg = await client.get_messages(rec.client_chat_id, ids=_src_msg_id)
                                        except Exception:
                                            _chk_msg = None
                                        if _chk_msg is None:
                                            print(f"[SKIP_DELETED_CLIENT_MSG] client_chat={rec.client_chat_id} msg_id={_src_msg_id} vendor_chat={v_chat_id}", flush=True)
                                            continue

                                    _batch_msg_key = (rec.client_chat_id, getattr(rec, "client_msg_id", None), getattr(m, "id", None))
                                    if _batch_msg_key in _batch_relayed_msg_ids:
                                        print(f"[SKIP_DUP_BATCH_MSG] client_chat={rec.client_chat_id} msg_id={getattr(rec, 'client_msg_id', None)} vendor_chat={v_chat_id}", flush=True)
                                        continue
                                    _batch_relayed_msg_ids.add(_batch_msg_key)
                                    _relay_key = (rec.client_chat_id, getattr(rec, "client_msg_id", None), out_text)
                                    _norm_out = (out_text or "").strip()
                                    _already_replied_same = False
                                    if _src_msg_id and _norm_out:
                                        try:
                                            async for _hist_m in client.iter_messages(rec.client_chat_id, min_id=_src_msg_id, limit=30):
                                                _rep = getattr(_hist_m, "reply_to", None)
                                                _rep_id = getattr(_rep, "reply_to_msg_id", None) if _rep else None
                                                if _rep_id == _src_msg_id and ((getattr(_hist_m, "raw_text", None) or getattr(_hist_m, "message", None) or "").strip() == _norm_out):
                                                    _already_replied_same = True
                                                    break
                                        except Exception:
                                            _already_replied_same = False
                                    if _relay_key in _sent_client_relays or _already_replied_same:
                                        print(f"[SKIP_DUP_CLIENT_RELAY] client_chat={rec.client_chat_id} msg_id={getattr(rec, 'client_msg_id', None)} vendor_chat={v_chat_id}", flush=True)
                                        continue
                                    _sent_client_relays.add(_relay_key)
                                    await asyncio.sleep(1.5)
                                    _relaying_client_chats.add(rec.client_chat_id)
                                    _bg_has_media = bool(is_bg_rq05 and getattr(m, "media", None))
                                    _bg_accts = tuple(sorted({str(x).lower() for x in (rules.extract_accounts(m_text or "") or rules.extract_accounts(out_text or "") or getattr(rec, "accounts", None) or []) if x}))
                                    _bg_acct_key = (rec.client_chat_id, "BG_FILE", _bg_accts) if (_bg_has_media and _bg_accts) else None
                                    _bg_any_acct_key = (rec.client_chat_id, "BG_ANY", _bg_accts) if (_bg_has_media and _bg_accts) else None
                                    if _bg_acct_key and _bg_acct_key in _sent_client_text_keys:
                                        print(f"[SKIP_DUP_BG_FILE] client_chat={rec.client_chat_id} accts={_bg_accts}", flush=True)
                                        continue
                                    sent_file = None
                                    if _bg_has_media:
                                        tmp_dir = Path("/tmp/robot_v2_demo_bg_files")
                                        tmp_dir.mkdir(parents=True, exist_ok=True)
                                        dl_path = await m.download_media(file=str(tmp_dir))
                                        if dl_path and Path(dl_path).exists():
                                            await _pace_wait_and_mark("relay", 1.0)
                                            sent_file = await client.send_file(
                                                rec.client_chat_id,
                                                dl_path,
                                                caption=out_text,
                                                reply_to=rec.client_msg_id,
                                            )
                                            if sent_file is not None and _bg_acct_key:
                                                _sent_client_text_keys.add(_bg_acct_key)
                                                if _bg_any_acct_key:
                                                    _sent_client_text_keys.add(_bg_any_acct_key)
                                    _rec_cid = getattr(rec, "client_chat_id", None) if rec else None
                                    _rec_mid = getattr(rec, "client_msg_id", None) if rec else None
                                    sent_any = True
                                    rules._last_relay_to_client_ts = time.monotonic()
                                    if _rec_mid and (_ccg_stopped(v_chat_id, _rec_mid) or _ccg_stopped(_rec_cid, _rec_mid)):
                                        print(f"[SKIP_RELAY_CROSS_STOPPED] client_chat={_rec_cid} msg_id={_rec_mid} vendor_chat={v_chat_id}", flush=True)
                                        continue
                                    if not _bg_has_media and sent_file is None:
                                        await _pace_wait_and_mark("relay", 1.0)
                                        print(f"[SENT_CLIENT] client_chat={rec.client_chat_id} msg_id={_rec_mid} vendor_chat={v_chat_id}", flush=True)
                                        await client.send_message(
                                            rec.client_chat_id,
                                            out_text,
                                            reply_to=rec.client_msg_id,
                                        )
                                        try:
                                            import json as _json
                                            from pathlib import Path as _Path
                                            _rec_accts = [a.lower().strip() for a in (getattr(rec, "accounts", None) or rules.extract_accounts(" ".join(x for x in (m_text or  orig_m_text or "") if x)) or []) if a]
                                            if not _rec_accts:
                                                _rec_accts = [f"_chat_{v_chat_id}"]
                                            _cur_fp = f"{(m_text or '').strip()}||{(orig_m_text or '').strip()}"
                                            for _ra in _rec_accts:
                                                _k_pair = (int(v_chat_id), str(_ra))
                                                if _k_pair in _recent_acct_relay_target:
                                                    del _recent_acct_relay_target[_k_pair]
                                                _recent_acct_relay_target[_k_pair] = {
                                                    "rec": rec,
                                                    "last_raw": _cur_fp,
                                                    "last_out": out_text,
                                                }
                                            while len(_recent_acct_relay_target) > 60:
                                                _oldest_k = next(iter(_recent_acct_relay_target))
                                                del _recent_acct_relay_target[_oldest_k]
                                            _acct_cache_file = _Path(__file__).resolve().parent / "_recent_acct_relay_target.json"
                                            _dump_list = []
                                            for (_vc_k, _sa_k), _v_obj in list(_recent_acct_relay_target.items())[-60:]:
                                                _r_obj = _v_obj.get("rec")
                                                _dump_list.append({
                                                    "vendor_chat_id": int(_vc_k),
                                                    "acct": str(_sa_k),
                                                    "client_chat_id": getattr(_r_obj, "client_chat_id", None),
                                                    "client_msg_id": getattr(_r_obj, "client_msg_id", None),
                                                    "raw_text": getattr(_r_obj, "raw_text"),
                                                    "last_raw": _v_obj.get("last_raw"),
                                                    "last_out": _v_obj.get("last_out"),
                                                })
                                            _tmp_cache = _acct_cache_file.with_suffix(".tmp")
                                            _tmp_cache.write_text(_json.dumps(_dump_list, ensure_ascii=False, indent=2), encoding="utf-8")
                                            _tmp_cache.replace(_acct_cache_file)
                                        except Exception as _e:
                                            print(f"[WARN] persist _recent_acct_relay_target failed: {_e}", flush=True)

                        elapsed = time.monotonic() - t0
                        if elapsed < 2.0:
                            await asyncio.sleep(2.0 - elapsed)
                    except asyncio.CancelledError:
                        pass
                    finally:
                        _vendor_sleep_until.pop(v_chat_id, None)
                        _vendor_wave_start.pop(v_chat_id, None)
                        _vendor_recent_ts.pop(v_chat_id, None)
                        _relaying_client_chats.clear()
                        _vendor_pending_batches.pop(v_chat_id, None)
                        _vendor_batch_tasks.pop(v_chat_id, None)

            async def _drain_vendor_group(v_chat_id: int) -> None:
                while _vendor_pending_batches.get(v_chat_id):
                    await _flush_vendor_batch(v_chat_id)
                _vendor_active_flush.pop(v_chat_id, None)

            cur_task = _vendor_active_flush.get(chat_id)
            if cur_task is None or cur_task.done():
                _vendor_active_flush[chat_id] = asyncio.create_task(_drain_vendor_group(chat_id))
            return
        # 客户群收到消息：1.5s 内分两次（0.75s + 0.75s）检查同事是否介入；误发“稍等”则双向撤回
        async def _poll_coworker_acted() -> bool:
            for seg in (1.25, 1.25):
                await asyncio.sleep(seg)
                try:
                    recent = await client.get_messages(chat_id, min_id=event.id, limit=15)
                except Exception:
                    recent = []
                for rm in (recent or []):
                    if getattr(rm, "id", 0) <= event.id:
                        continue
                    r_sender = getattr(rm, "sender", None)
                    r_uname = getattr(r_sender, "username", None) if r_sender is not None else None
                    if rules.is_coworker(rm.sender_id, r_uname):
                        _coworker_taken_over_clients.add(chat_id)
                        return True
            return False

        _vendor_result_markers = (
            "查询已完成，结果如下",
            "查询已完成,结果如下",
            "以上结果仅依据目前",
            "未发现该玩家存在任何",
            "关注",
            "洗牌",
            "截图",
        )
        _ignore_6_markers = (
            "订单明细",
            "开牌结果",
            "开奖结果",
            "开奖记录",
            "派彩详情",
            "派彩结果",
            "明细",
            "余额",
        )
        _t_cur = text or ""
        if any(k in _t_cur for k in _ignore_6_markers) or any(m in _t_cur for m in _vendor_result_markers):
            print(f"[IGNORE_6_MARKERS] client_chat={chat_id} text={_t_cur!r}", flush=True)
            return

        coworker_acted = await _poll_coworker_acted()
        if coworker_acted or not rules.can_send_wait_in_client(chat_id, text, coworker_acted=coworker_acted):
            print(f"[ABORT_WAIT_CW] client_chat={chat_id} coworker_acted={coworker_acted} text={text!r}", flush=True)
            return

        if chat_id in _relaying_client_chats:
            return
        await _pace_wait_and_mark("relay", 1.0)
        wait_msg = None
        if await _p1s_prev_msg_is_my_wait(client, chat_id):
            print(f"[SKIP_DUP_WAIT] prev1_self_only src=relay chat={chat_id} msg_id={getattr(event, 'id', None)} (continue task)", flush=True)
            await asyncio.sleep(1.8)
        else:
            wait_msg = await client.send_message(chat_id, "稍等")
            rules.mark_wait_sent(chat_id)
            wait_msg_id = getattr(wait_msg, "id", None)
            _chk_vendor_id = next((r.vendor_chat_id for r in routes if getattr(r, "vendor_chat_id", None)), None)
            if _chk_vendor_id and await _ccg_watch(client, chat_id, _chk_vendor_id, getattr(event, "id", None), wait_msg, rules.is_coworker, getattr(rules, "coworker_ids", None), delay=1.8):
                print(f"[CROSS_RECALL_WAIT] send_chat={chat_id} check_chat={_chk_vendor_id} msg_id={wait_msg_id}", flush=True)
                return

            await asyncio.sleep(1.8)

        try:
            post_recent = await client.get_messages(chat_id, min_id=(wait_msg_id or event.id), limit=15)
        except Exception:
            post_recent = []
        _wait_id = getattr(wait_msg, "id", None)
        _wait_dt = getattr(wait_msg, "date", None)
        try:
            prior_msgs = await client.get_messages(chat_id, max_id=(_wait_id or event.id), limit=20)
        except Exception:
            prior_msgs = []
        cw_acted_before_my_wait = any(
            getattr(rm, "id", 0) < (_wait_id or 0)
            and getattr(rm, "id", 0) >= getattr(event, "id", 0)
            and (
                _wait_dt is None
                or getattr(rm, "date", None) is None
                or getattr(rm, "date") <= _wait_dt
            )
            and rules.is_coworker(
                rm.sender_id,
                getattr(getattr(rm, "sender", None), "username", None) if getattr(rm, "sender", None) is not None else None,
            )
            for rm in (prior_msgs or [])
        )
        if cw_acted_before_my_wait and _wait_id is not None:
            try:
                await client.delete_messages(chat_id, [_wait_id], revoke=True)
                print(f"[RECALL_WAIT_AFTER_CW] client_chat={chat_id} recalled msg_id={_wait_id}", flush=True)
            except Exception as e:
                print(f"[RECALL_WAIT_ERR] client_chat={chat_id} err={e!r}", flush=True)
            return

        t0 = time.monotonic()
        _ev_sid = getattr(event, "sender_id", None)
        dispatches = rules.prepare_vendor_dispatches(
            chat_id,
            event.id,
            text,
            sender_id=_ev_sid,
            is_coworker=rules.is_coworker(_ev_sid, None),
        )
        elapsed = time.monotonic() - t0
        if elapsed < 2.0:
            await asyncio.sleep(2.0 - elapsed)

        print(f"[DISPATCH] client_chat={chat_id} count={len(dispatches)} text={text!r}", flush=True)
        for route, payload_text, rec in dispatches:
            if not payload_text.strip():
                continue
            try:
                sent = await _pace_wait_and_mark("relay", 1.0); await client.send_message(route.vendor_chat_id, payload_text)
                print(f"[SENT_VENDOR] chat_id={route.vendor_chat_id} title={route.vendor_chat_title} msg_id={getattr(sent, 'id', None)} payload={payload_text!r}", flush=True)
                if sent is not None:
                    rules.sent_to_vendor[(route.vendor_chat_id, sent.id)] = rec
            except Exception as e:
                print(f"[SEND_ERR] chat_id={route.vendor_chat_id} title={route.vendor_chat_title} err={e!r}", flush=True)

    print(f"relay_v2 started. matched vendor groups: {len(vendor_chat_ids)}", flush=True)
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())


_GLOBAL_SEND_LOCK = None
_GLOBAL_SEND_LOOP = None
_GLOBAL_LAST_SEND_TS = 0.0

