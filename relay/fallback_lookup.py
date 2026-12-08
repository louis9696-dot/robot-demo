from relay_rules import ClientQueryRecord
import re
import time

VENDOR_ALIASES = {
    "d16": ["d16", "VendorD", "VendorD_Plat", "VendorD_Chess", "VendorD_Live"],
    "v_demo_02": ["v_demo_02", "demo_slot_a", "v_demo_02", "demo_slot_s"],
    "v_demo_01": ["v_demo_01", "DemoVendorA", "demo_vendor_01_sub"],
    "C01": ["c01", "c01", "c01视讯", "demoplat"],
    "C15": ["c15", "c15", "c15视讯"],
    "v_demo_08": ["v_demo_08", "demo_ent_a", "demo_card_a", "demo_luck_a"],
    "v_demo_13": ["v_demo_13", "demo_game_g"],
    "v_demo_14": ["v_demo_14", "demo_sports_b"],
    "v_demo_08": ["v_demo_08", "demo_vendor_06_sub1", "demo_vendor_06_sub2", "DemoVendor"],
    "v_demo_19": ["v_demo_19", "demo_live_b"],
    "v_demo_11": ["v_demo_11", "demo_sports_a"],
    "v_demo_20": ["v_demo_20", "demo_slot_b"],
    "v_demo_06": ["v_demo_06"],
    "v_demo_12": ["v_demo_12", "demo_slot_c"],
    "V_MG": ["v_mg", "demo_plat_d", "demo_slot_d"],
    "v_demo_04": ["v_demo_04"],
    "v_demo_03": ["v_demo_03"],
    "v_demo_15": ["v_demo_15"],
    "c16": ["c16", "db", "demo_live_j", "vendoro_live"],
}


def _norm_title(s: str) -> str:
    return re.sub(r"\s+", (s or "").lower())


def _is_special_xt_group(vendor_title: str) -> bool:
    t = _norm_title(vendor_title)
    if not t:
        return False
    if "demo_tech_group_a" in t or "demo_tech_group_b" in t:
        return True
    return "xt-demovendor" in t and "v_demo_19" in t and "v_demo_11" in t and "v_demo_20" in t


def _route_terms_for_vendor(rules, vendor_chat_id: int, vendor_title: str, vendor_key) -> list:
    terms: list[str] = []

    def _add(val):
        if not val:
            return
        if isinstance(val, (list, tuple, set)):
            for item in val:
                _add(item)
            return
        s = str(val).strip().lower()
        if len(s) >= 2 and s not in terms:
            terms.append(s)

    routes = getattr(rules, "routes", None) if rules is not None else None
    if isinstance(routes, (list, tuple)):
        for r in routes:
            rcid = getattr(r, "vendor_chat_id", None)
            rtitle = getattr(r, "vendor_chat_title") or ""
            match_by_id = vendor_chat_id is not None and rcid == vendor_chat_id
            match_by_title = bool(vendor_title and rtitle and _norm_title(vendor_title) == _norm_title(rtitle))
            if match_by_id or match_by_title:
                _add(getattr(r, "canonical"))
                _add(getattr(r, "display"))
                _add(getattr(r, "aliases", []))
                if not _is_special_xt_group(vendor_title):
                    _add(rtitle)

    if vendor_key:
        _add(vendor_key)
        _add(VENDOR_ALIASES.get(vendor_key, []))

    return terms


def extract_acct_and_vendor(text: str, vendor_title: str):
    combined = f"{text or ''}\n{vendor_title or ''}"
    accts = []
    for m in re.finditer(r"\b([a-z]{2,4}\d{4,12})\b", combined, re.I):
        a = m.group(1).lower()
        if a not in accts:
            accts.append(a)
    for m in re.finditer(r"\b(?=[a-zA-Z0-9_]*\d)(?=[a-zA-Z0-9_]*[a-zA-Z])[a-zA-Z0-9_]{6,24}\b", text or ""):
        a = m.group(0).lower()
        if not a.startswith("prc") and a not in accts:
            accts.append(a)

    search_blob = combined.lower()
    vendor_key = None
    for k, aliases in VENDOR_ALIASES.items():
        if any(al in search_blob for al in aliases):
            vendor_key = k
            break
    return accts, vendor_key


async def find_client_rec(
    client,
    rules,
    *,
    vendor_chat_id: int,
    vendor_title: str,
    vendor_chat_ids,
    my_id,
    reply_text: str,
    orig_text: str,
):
    merged = f"{reply_text or ''}\n{orig_text or ''}"
    title_for_extract = "" if _is_special_xt_group(vendor_title) else vendor_title
    accts, vendor_key = extract_acct_and_vendor(merged, title_for_extract)
    if not accts:
        return None
    aliases = _route_terms_for_vendor(rules, vendor_chat_id, vendor_title, vendor_key)
    for acct in accts:
        best_msg = None
        fallback_msg = None
        async for msg in client.iter_messages(None, search=acct, limit=200):
            cid = getattr(msg, "chat_id", None)
            if not cid or cid == vendor_chat_id or cid in vendor_chat_ids:
                continue
            if getattr(msg, "out", False) or (my_id and getattr(msg, "sender_id", None) == my_id):
                continue
            _fb_sender = getattr(msg, "sender", None)
            _fb_uname = getattr(_fb_sender, "username", None) if _fb_sender is not None else None
            if rules.is_coworker(getattr(msg, "sender_id", None), _fb_uname):
                continue
            txt = getattr(msg, "raw_text") or ""
            if not isinstance(txt, str):
                txt = getattr(txt, "raw_text", None) or getattr(txt, "text", None) or str(txt or "")
            if any(k in txt for k in ("查询已完成", "调查结果", "未发现任何异常", "派彩结果均属正常", "提交过风控调查")):
                continue
            if not getattr(msg, "is_group", False) and not getattr(msg, "is_channel", False):
                continue
            txt = getattr(msg, "raw_text") or ""
            if acct not in txt.lower():
                continue
            if fallback_msg is None:
                fallback_msg = msg
            if aliases and any(al in txt.lower() for al in aliases):
                best_msg = msg
                break
        hit = best_msg or fallback_msg
        if hit is not None:
            if True:
                return ClientQueryRecord(
                    client_chat_id=hit.chat_id,
                    client_msg_id=hit.id,
                    raw_text=getattr(hit, "raw_text") or 
                    accounts=[acct],
                    matched_vendors=[vendor_key] if vendor_key else [],
                    created_at=time.monotonic(),
                )
    return None
