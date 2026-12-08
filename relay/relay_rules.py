import re
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

MEMBER_PREFIXES: Tuple[str, ...] = (
    "c01", "c02", "c05", "c06", "c04", "c11", "c12", "c07", "c03", "c08", "c10", "c16", "c13", "c15", "c14", "c09"
)

ACCOUNT_RE = re.compile(
    rf"(?<![a-zA-Z0-9])(?:{'|'.join(MEMBER_PREFIXES)})[a-zA-Z0-9_-]{{1,20}}(?![a-zA-Z0-9_-])",
    re.IGNORECASE,
)

CHECK_KEYWORDS: Tuple[str, ...] = (
    "正常", "是否正常", "订单正常吗", "这单正常吗", "正不正常", "看看正不正常",
    "异常", "订单是否异常", "订单有异常吗", "有没有异常", "查一下异常", "异常投注",
    "问题", "有没有问题", "这单有问题吗", "帮看下有没有问题", "看看啥情况",
    "风控", "风控正常吗", "风控过得了吗", "这单风控怎么说", "要不要走风控",
    "互核", "有没有互核", "互核了吗", "是不是互核", "帮查下互核",
    "对刷", "是不是对刷", "互刷", "刷水", "有没有刷水", "套利", "刷单", "有没有恶意刷单",
    "违规", "有没有违规", "违规下注吗", "算不算违规",
    "同IP", "同ip", "同设备", "关联账号", "串关异常",
    "查订单", "查一下订单", "订单查一下", "查下这单", "查主订单", "查下", "查单",
    "待结算", "有没有待结算", "结算了吗", "怎么还没结算", "卡单", "掉单",
    "派彩", "没派彩", "派彩异常", "输赢对不上",
    "流水", "有效流水", "算不算有效流水", "这笔算流水吗",
    "查3", "查3天", "查三天", "3天内", "近3天", "近三天",
    "查7", "查7天", "查七天", "一周内", "近一周", "近七天",
    "今天", "查今天", "昨天+今天", "昨天和今天", "昨天今天", "本月", "查本月",
    "赠送回合", "赠送轮次", "购买", "购买赠送回合", "购买赠送轮次",
    "藏分", "有没有藏分", "卡分", "爆分", "RTP", "rtp", "杀率",
    "危险球", "走飞", "滚球异常", "取消", "退本", "无效订单",
    "露点", "飞牌", "开奖异常", "限红", "限红违规",
)

DYNAMIC_DAYS_RE = re.compile(r"(?:查\s*(\d{1,3})\s*天?|(\d{1,3})\s*天(?:内|前|记录|订单|流水)?|近\s*(\d{1,3})\s*天?)")
PRESERVE_LINE_WORDS: Tuple[str, ...] = ("是否正常", "待结算", "赠送回合", "赠送轮次", "购买")

FALLBACK_REPLACE_WORDS: Tuple[str, ...] = (
    "有没有互核", "互核了吗", "是不是互核", "帮查下互核", "互核",
    "有没有违规", "违规下注吗", "算不算违规", "违规",
    "有没有刷水", "刷水", "套利", "有没有恶意刷单", "刷单",
    "是不是对刷", "对刷", "互刷", "异常投注",
    "查订单", "查一下订单", "订单查一下", "查下这单", "查主订单", "查下", "查单",
    "正常", "异常", "问题", "风控", "流水", "结算",
)

NOTICE_EXCLUDE_PHRASES: Tuple[str, ...] = (
    "前端域名", "重新调整更新", "清除缓存", "游戏链接失效", "线路", "域名",
    "延迟开奖", "开奖源", "待恢复", "已恢复", "维护", "公告", "通知",
    "已加白", "加白", "后台", "层级", "代付", "滑块",
)

QUERY_RESULT_KEEP_PHRASES: Tuple[str, ...] = (
    "订单", "互核", "对刷", "平衡", "派彩", "待结算", "赠送回合", "赠送轮次",
    "风控", "异常投注", "无异常", "暂无异常", "正常的", "正常哦", "RTP", "rtp",
    "盈亏", "盈利", "亏损", "流水", "核查结论", "投注",
)

RISK_TRANSFER_PHRASES: Tuple[str, ...] = (
    "您好，我们将会提交给相关人员进行风控调查处理，调查完毕后将会第一时间通知您 谢谢",
    "您好，我们将会提交给相关人员进行风控调查处理，调查完毕后将会第一时间通知您",
    "提交给相关人员进行风控调查处理",
    "进行风控调查处理",
    "调查完毕后将会第一时间通知您",
)

WAIT_PHRASES: Tuple[str, ...] = (
    "您好请稍等", "您好，请稍等", "请稍等", "稍等一下", "稍等片刻", "麻烦稍等", "亲稍等", "好的稍等",
    "您好请稍候", "您好，请稍候", "请稍候", "稍候一下", "稍候片刻", "麻烦稍候", "亲稍候", "好的稍候",
    "正在查询", "正在查", "查询中", "核实中", "处理中", "帮您查一下", "帮查一下",
    "稍后回复", "稍后复", "马上看", "等一下", "等下", "稍等", "稍候",
)

BG_FISHING_RTP_FULL = (
    "经确认，上述玩家帐号于【街机游戏】中未发现异常投注行为。"
    "我方街机游戏采用 RTP 机制进行控制，因此玩家盈利金额出现一定程度的波动属于正常情况。"
)
BG_FISHING_RTP_SHORT = "经确认，上述玩家帐号于【街机游戏】中未发现异常投注行为。"
SPECIAL_EVO_FB_PP_TITLE = "Demo_Tech_Group_A"

VENDOR_FORWARD_BLOCK_PHRASES: Tuple[str, ...] = (
    "案件号：", "案件号:", "demo_risk_bot",
    "不会再次受理相关的风控调查请求", "已提交过风控调查申请",
    "处于我方监控范围内", "状态及派彩均属正常",
    "经核实该会员", "查询已完成，结果如下", "调查结果：",
    "经厂商核实", "我们将会提交给相关人员进行风控调查处理",
)



@dataclass
class RouteEntry:
    canonical: str
    display: str
    vendor_chat_id: int
    vendor_chat_title: str
    aliases: List[str] = field(default_factory=list)
    account_only: bool = False


@dataclass
class ClientQueryRecord:
    client_chat_id: int
    client_msg_id: int
    raw_text: str
    accounts: List[str]
    matched_vendors: List[str]
    created_at: float = field(default_factory=time.monotonic)
    sender_id: Optional[int] = None
    sender_username: Optional[str] = None
    is_coworker: bool = False



_SOOTHING_WAIT_PHRASES = (
    "稍等",
    "稍后",
    "稍候",
    "正在核实",
    "马上为您查询",
    "立即为您确认",
    "请您稍等",
    "还请稍等",
)

_RESULT_CONCLUSION_HINTS = (
    "正常",
    "异常",
    "已结算",
    "待结算",
    "未发现",
    "不存在",
    "案件号",
    "PRC",
    "已加白",
    "退还",
    "作废",
    "亏损",
    "盈利",
    "投注",
    "派彩",
    "赠送轮次",
    "购买赠送回合",
)

_WAIT_ONLY_RE = re.compile(
    r"^(?:您好|你好|好的|好哒|收到|明白|了解|嗯嗯|嗯|哦|啊|呢|呀|吧|啦|哈|亲|贵司|这边|我方|我们|已收到|已经收到|请|还请|您|先|[\s,，。！!~～、:：（）()\[\]【】])*"
    r"(?:稍等|稍候|稍后|等一下|等下|马上为您查询|立即为您确认|正在为您查询|正在核实|为您核实|为您查询|反馈确认|查看一下|核实处理|提交给相关人员)"
    r"(?:一下|下|哦|呢|呀|吧|啦|哈|啊|的|了|请|您|[\s,，。！!~～、.])*$"
)

def _is_soothing_wait_text(text: str) -> bool:
    t = (text or "").strip()
    if not t:
        return False
    if any(k in t for k in _RESULT_CONCLUSION_HINTS):
        return False
    if len(t) <= 35 and any(w in t for w in _SOOTHING_WAIT_PHRASES):
        return True
    return bool(_WAIT_ONLY_RE.match(t))


class NewRelayRules:
    def __init__(
        self,
        routes: List[RouteEntry],
        coworker_ids: Set[int],
        my_user_id: int,
        coworker_usernames: Optional[Set[str]] = None,
    ):
        self.routes = routes
        self.coworker_ids = set(coworker_ids)
        self.my_user_id = my_user_id
        self.coworker_usernames: Set[str] = {
            str(u).strip().lstrip("@").lower()
            for u in (coworker_usernames or set())
            if str(u).strip().lstrip("@")
        }

        self._alias_map: List[Tuple[str, RouteEntry]] = []
        for r in routes:
            tokens = set([r.canonical.lower(), r.display.lower()] + [a.lower() for a in r.aliases])
            for tok in tokens:
                if tok.strip():
                    self._alias_map.append((tok.strip(), r))
        self._alias_map.sort(key=lambda x: len(x[0]), reverse=True)

        self._last_wait_at: Dict[int, float] = {}
        self.wait_merge_window: float = 2.0
        self.sent_to_vendor: Dict[Tuple[int, int], ClientQueryRecord] = {}
        self.client_records: Dict[int, List[ClientQueryRecord]] = {}

    def is_coworker(self, user_id: Optional[int], username: Optional[str] = None) -> bool:
        if user_id is not None and user_id in self.coworker_ids:
            return True
        uname = (username or "").strip().lstrip("@").lower()
        return bool(uname and uname in self.coworker_usernames)

    def extract_accounts(self, text: str) -> List[str]:
        raw = text or ""
        third_party_lines = []
        for ln in raw.splitlines():
            s = ln.strip()
            if re.search(r"三方(?:平台)?(?:账[号戶]|会员)", s):
                third_party_lines.append(ln)

        target_src = "\n".join(third_party_lines) if third_party_lines else raw
        out: List[str] = []
        seen: Set[str] = set()
        for m in ACCOUNT_RE.finditer(target_src):
            acc = m.group(0)
            key = acc.lower()
            if re.match(r"^([a-z]{2,})\1+[a-z]", key):
                continue
            if key not in seen:
                seen.add(key)
                out.append(acc)
        return out
    def has_check_keyword(self, text: str) -> bool:
        t = text or ""
        t_low = t.lower()
        return any(k.lower() in t_low for k in CHECK_KEYWORDS) or bool(DYNAMIC_DAYS_RE.search(t))

    def find_vendors_in_text(self, text: str) -> List[RouteEntry]:
        text = re.sub(r"(?i)(?<![a-z0-9_])c01(?:-[a-z0-9_]+|\d+[a-z0-9_-]*)", " ", text or "")
        t_low = (text or "").lower()
        hits: List[Tuple[int, RouteEntry]] = []
        seen: Set[str] = set()
        for tok, route in self._alias_map:
            if not tok:
                continue
            if re.fullmatch(r"[a-z0-9]+", tok):
                m_tok = re.search(
                    rf"(?<![a-z0-9])(?:\(|\[|【|（)?{re.escape(tok)}(?:\)|\]|】|）)?(?![a-z0-9])",
                    t_low,
                )
                pos = m_tok.start() if m_tok else -1
            else:
                pos = t_low.find(tok)
            if pos != -1 and route.canonical not in seen:
                seen.add(route.canonical)
                hits.append((pos, route))
        hits.sort(key=lambda x: x[0])
        return [r for _, r in hits]

    def is_vendor_result_or_forward(self, text: str) -> bool:
        t = text or ""
        return any(p in t for p in VENDOR_FORWARD_BLOCK_PHRASES)

    def can_send_wait_in_client(self, client_chat_id: int, text: str, coworker_acted: bool) -> bool:
        _t = text or ""
        if coworker_acted or self.is_vendor_result_or_forward(_t) or any(
            k in _t for k in ("订单明细", "开牌结果", "开奖结果", "开奖记录", "派彩详情", "派彩结果", "明细", "余额")
        ):
            return False
        accounts = self.extract_accounts(text)
        vendors = self.find_vendors_in_text(text)
        if not accounts or not vendors:
            return False
        now = time.monotonic()
        if (now - self._last_wait_at.get(client_chat_id, 0.0)) < self.wait_merge_window:
            return False
        return True

    def mark_wait_sent(self, client_chat_id: int) -> None:
        self._last_wait_at[client_chat_id] = time.monotonic()

    def _strip_account_and_vendor(self, text: str) -> str:
        cleaned = ACCOUNT_RE.sub(" ", text or "")
        for _, r in self._alias_map:
            for tok in set([r.canonical, r.display] + r.aliases):
                if tok:
                    cleaned = re.sub(re.escape(tok), " ", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"[\r\n]+", " ", cleaned)
        return re.sub(r"[ \t]+", " ", cleaned).strip(" ，,。:：;；!！?？()（）[]【】")

    def _longest_period(self, line: str) -> Optional[str]:
        scored: List[Tuple[int, str]] = []
        if any(k in line for k in ("昨天+今天", "昨天和今天", "昨天今天")):
            scored.append((25, "昨天今天"))
        if "本月" in line:
            scored.append((300, "本月"))

        for m in DYNAMIC_DAYS_RE.finditer(line):
            num = m.group(1) or m.group(2) or m.group(3)
            if num:
                n = int(num)
                scored.append((n * 10, f"{n}天"))

        if any(k in line for k in ("查7天", "查七天", "一周内", "近一周", "近七天")):
            scored.append((70, "7天"))
        if any(k in line for k in ("查3天", "查三天", "3天内", "近3天", "近三天")):
            scored.append((30, "3天"))
        if "今天" in line:
            scored.append((10, "今天"))

        if not scored:
            return None
        scored.sort(key=lambda x: x[0], reverse=True)
        return scored[0][1]

    def extract_reason_from_line(self, line: str) -> Optional[str]:
        s = (line or "").strip()
        if not s:
            return None

        if any(k in s for k in ("订单看一下", "订单查一下")):
            return "查7天订单是否正常"

        if "查一下" in s:
            if any(w in s for w in ("赠送回合", "待结算")):
                return s
            return "查7天订单是否正常"

        _rem_cha = self._strip_account_and_vendor(s)
        if _rem_cha == "查" or re.fullmatch(r"[\s()（）\[\]【】:：-]*查[\s()（）\[\]【】:：-]*", s):
            return "查7天订单是否正常"

        if _line_has_days_and_normal(s):
            return s

        period = self._longest_period(s)

        if any(w in s for w in PRESERVE_LINE_WORDS):
            cleaned = self._strip_account_and_vendor(s)
            if cleaned:
                return cleaned
            return f"查{period}订单是否正常" if period else "查订单是否正常"

        if period:
            return f"查{period}订单是否正常"

        if not period and "正常" in s:
            return "查7天订单是否正常"

        s_low = s.lower()
        if any(w.lower() in s_low for w in FALLBACK_REPLACE_WORDS):
            if any(k in s_low for k in ("互核", "对刷", "互刷", "刷水", "套利", "刷单")):
                return "查7天订单是否正常"
            if "风控" in s_low:
                return "核查风控情况"
            if "流水" in s_low:
                return "核查流水情况"
            if any(k in s_low for k in ("待结算", "结算", "派彩", "卡单", "掉单")):
                return "核查结算与派彩情况"
            if any(k in s_low for k in ("违规", "限红", "异常", "问题")):
                return "核查订单是否异常"
            return "查订单是否正常"

        return None

    def prepare_vendor_dispatches(
        self,
        client_chat_id: int,
        client_msg_id: int,
        raw_text: str,
        unknown_vendor_names: Optional[List[str]] = None,
        sender_id: Optional[int] = None,
        sender_username: Optional[str] = None,
        is_coworker: Optional[bool] = None,
    ) -> List[Tuple[RouteEntry, str, ClientQueryRecord]]:
        if self.is_vendor_result_or_forward(raw_text) or any(
            k in (raw_text or "")
            for k in ("订单明细", "开牌结果", "开奖结果", "开奖记录", "派彩详情", "派彩结果", "明细", "余额")
        ):
            return []
        accounts = self.extract_accounts(raw_text)
        vendors = self.find_vendors_in_text(raw_text)
        if not accounts or not vendors:
            return []

        text_no_unknown = raw_text
        for unk in (unknown_vendor_names or []):
            if unk:
                text_no_unknown = re.sub(re.escape(unk), text_no_unknown, flags=re.IGNORECASE)

        reasons: List[str] = []
        for raw_ln in text_no_unknown.splitlines():
            ln = raw_ln.strip()
            if not ln:
                continue
            reason = self.extract_reason_from_line(ln)
            if reason and reason not in reasons:
                reasons.append(reason)

        if any(k in text_no_unknown for k in ("订单看一下", "订单查一下")) and "查7天订单是否正常" not in reasons:
            reasons.insert(0, "查7天订单是否正常")
        elif "查一下" in text_no_unknown and not any(w in text_no_unknown for w in ("赠送回合", "待结算")):
            if "查7天订单是否正常" not in reasons:
                reasons.insert(0, "查7天订单是否正常")

        _days_normal_line = _extract_days_normal_line(text_no_unknown)
        if _days_normal_line and _days_normal_line not in reasons:
            reasons.insert(0, _days_normal_line)

        if not reasons:
            edited = self._strip_account_and_vendor(text_no_unknown)
            reasons.append(edited if edited else "查订单是否正常")

        allowed_prefixes = tuple(str(x).lower() for x in MEMBER_PREFIXES)
        dispatch_accounts = [
            a for a in (accounts or [])
            if str(a).strip().lower().startswith(allowed_prefixes)
        ]
        if not dispatch_accounts:
            return []
        _keep_accts = {str(a).strip().lower() for a in dispatch_accounts}
        _cleaned_reasons = []
        for _r in (reasons or []):
            _toks = [t for t in str(_r).split() if not (t.lower() not in _keep_accts and len(t) >= 5 and any(c.isalpha() for c in t) and any(c.isdigit() for c in t))]
            _s = " ".join(_toks).strip()
            if _s and _s not in _cleaned_reasons:
                _cleaned_reasons.append(_s)
        reasons = _cleaned_reasons

        _cw = bool(is_coworker) if is_coworker is not None else bool(self.is_coworker(sender_id, sender_username))
        rec = ClientQueryRecord(
            client_chat_id=client_chat_id,
            client_msg_id=client_msg_id,
            raw_text=raw_text,
            accounts=dispatch_accounts,
            matched_vendors=[v.canonical for v in vendors],
            sender_id=sender_id,
            sender_username=sender_username,
            is_coworker=_cw,
        )
        self.client_records.setdefault(client_chat_id, []).append(rec)

        dispatches: List[Tuple[RouteEntry, str, ClientQueryRecord]] = []
        for route in vendors:
            if getattr(route, "account_only", False):
                payload = "\n".join(dispatch_accounts).strip()
            else:
                vendor_name = route.display or route.canonical.upper()
                _direct_terms = ("是否正常", "待结算", "赠送回合", "赠送轮次", "购买")
                _valid_query_markers = ('正常', '异常', '订单', '互核', '对刷', '互刷', '刷水', '套利', '违规', '风控', '待结算', '结算', '派彩', '卡单', '掉单', '赠送回合', '赠送轮次', '购买', '流水', '输赢', 'RTP', 'rtp', '查')
                _picked = ""
                for _r in (reasons or []):
                    _rt = (_r or "").strip()
                    if _rt and any(_k in _rt for _k in _direct_terms):
                        _picked = _rt
                        break
                if _picked:
                    tail_query = _picked
                else:
                    _cand = ""
                    for _r in (reasons or []):
                        _rt = (_r or "").strip()
                        if _rt and _rt != "查订单是否正常" and any(_k in _rt for _k in _valid_query_markers):
                            _cand = _rt
                            break
                    tail_query = _cand or "查7天订单是否正常"
                lines_out = [vendor_name] + list(dispatch_accounts) + [tail_query]
                payload = "\n".join(lines_out).strip()
            dispatches.append((route, payload, rec))


        return dispatches

    def is_pure_wait_reply(self, text: str) -> bool:
        return _is_soothing_wait_text(text)


    def filter_vendor_reply(self, text: str) -> Tuple[bool, str]:
        if _is_soothing_wait_text(text) or any(w in (text or "") for w in ("稍等",) + tuple(WAIT_PHRASES)):
            return True
        t = (text or "").strip()
        if not t:
            return True
        if any(p in t for p in RISK_TRANSFER_PHRASES):
            return True
        if not self.extract_accounts(t):
            if any(p in t for p in NOTICE_EXCLUDE_PHRASES) and not any(k in t for k in QUERY_RESULT_KEEP_PHRASES):
                return True

        kept_lines: List[str] = []
        has_non_empty = False
        for ln in t.splitlines():
            s = ln.strip()
            if not s:
                kept_lines.append("")
                continue
            for wp in sorted(WAIT_PHRASES, key=len, reverse=True):
                if s == wp:
                    s = ""
                    break
                if s.startswith(wp) and len(s) <= len(wp) + 8:
                    s = s[len(wp):].strip(" ：:，,。!！~～")
                elif s.endswith(wp) and len(s) <= len(wp) + 8:
                    s = s[: -len(wp)].strip(" ：:，,。!！~～")
            if s:
                has_non_empty = True
                kept_lines.append(s)
            else:
                kept_lines.append("")

        result = "\n".join(kept_lines)
        result = re.sub(r"\n{3,}", "\n\n", result).strip("\n")
        if not has_non_empty or not result.strip():
            return True
        return False, result


    def infer_vendor_from_title(self, vendor_chat_id: int, vendor_chat_title: str) -> Optional[str]:
        route_by_chat = next((r for r in self.routes if r.vendor_chat_id == vendor_chat_id), None)

        is_special_multi = (
            vendor_chat_id == -1000000000001
            or (SPECIAL_EVO_FB_PP_TITLE in (vendor_chat_title or ""))
        )

        if is_special_multi:
            src_probe = " ".join(
                x for x in (orig_text or  getattr(rec, "raw_text") if rec else "") if x
            )
            tag = ""
            m = re.search(r"\b(v_demo_19|v_demo_11|v_demo_20)\b", src_probe, re.IGNORECASE)
            if m:
                raw_tok = m.group(1)
                tag = raw_tok
            elif "v_demo_11体育" in src_probe:
                tag = "v_demo_11"
            if tag and not re.search(rf"(?<![A-Za-z0-9_]){re.escape(tag)}(?![A-Za-z0-9_])", cleaned, re.IGNORECASE):
                cleaned = f"{cleaned} {tag}"
            return cleaned

        orig_vendors = self.find_vendors_in_text(orig_text) if orig_text else []
        client_raw = getattr(rec, "raw_text") if rec else ""
        client_vendors = self.find_vendors_in_text(client_raw) if client_raw else []
        reply_vendors = self.find_vendors_in_text(raw_vendor_reply) if raw_vendor_reply else []

        chosen_label = ""
        if orig_vendors:
            chosen_label = orig_vendors[0].display or orig_vendors[0].canonical.upper()
        elif reply_vendors:
            chosen_label = reply_vendors[0].display or reply_vendors[0].canonical.upper()
        elif rec and getattr(rec, "matched_vendors", None) and len(rec.matched_vendors) == 1:
            only_v = rec.matched_vendors[0]
            route_match = next((r for r in self.routes if r.canonical == only_v), None)
            chosen_label = (route_match.display if route_match and route_match.display else only_v.upper())
        elif route_by_chat:
            chosen_label = route_by_chat.display or route_by_chat.canonical.upper()
        elif vendor_chat_title:
            title_vendors = self.find_vendors_in_text(vendor_chat_title)
            if title_vendors:
                chosen_label = title_vendors[0].display or title_vendors[0].canonical.upper()

        has_other_vendor_in_client = False
        if client_vendors:
            c_canons = {v.canonical for v in client_vendors}
            chosen_canon = (
                orig_vendors[0].canonical if orig_vendors
                else (route_by_chat.canonical if route_by_chat else "")
            )
            if len(c_canons) > 1 or (chosen_canon and (c_canons - {chosen_canon})):
                has_other_vendor_in_client = True

        if chosen_label and (
            has_other_vendor_in_client
            or (rec and len(getattr(rec, "matched_vendors", []) or []) > 1)
        ):
            if chosen_label not in cleaned:
                cleaned = f"{cleaned}\n{chosen_label}"

        return cleaned
    def _extract_vendor_keys_from_text(self, text: str) -> set:
        low = (text or "").lower()
        keys = set()
        for r in getattr(self, "routes", []) or []:
            tokens = [
                getattr(r, "canonical"),
                getattr(r, "display"),
                getattr(r, "vendor_chat_title"),
            ] + list(getattr(r, "aliases", None) or [])
            if any(t and str(t).strip().lower() in low for t in tokens):
                if getattr(r, "canonical"):
                    keys.add(str(r.canonical).lower())
                if getattr(r, "display"):
                    keys.add(str(r.display).lower())
        vmap = {
        "v_demo_12": ("v_demo_12", "demo_slot_c"),
        "v_demo_04": ("v_demo_04",),
        "v_mg": ("v_mg", "demo_plat_d", "demo_slot_d"),
        "v_demo_03": ("v_demo_03", "demo_slot_e"),
        "c16": ("c16", "db", "demo_live_j", "vendoro_live", "vendoro_sport", "Demo_VendorO_Sport"),
        "d16": ("d16", "VendorD", "VendorD_Plat", "VendorD_Chess", "VendorD_Live"),
        "v_demo_14": ("v_demo_14", "demo_sports_b"),
        "v_demo_20": ("v_demo_20", "demo_slot_b"),
        "v_demo_08": ("v_demo_08", "v_demo_08_8", "demo_ent_a", "demo_card_a", "demo_luck_a", "demo_card_b"),
        "v_demo_01": ("v_demo_01", "DemoVendorA", "demo_vendor_01_sub"),
        "d07": ("d07", "VendorC", "VendorC_Chess", "VendorC_Demo"),
        "c01": ("c01", "c01视讯", "c15", "demoplat"),
        "v_demo_11": ("v_demo_11", "demo_sports_a"),
        "v_demo_06": ("v_demo_06", "demo_slot_f", "demo_fish_f"),
        "d05": ("d05", "lc", "VendorB", "VendorB_Chess"),
        "v_demo_15": ("v_demo_15", "demo_plat_h", "demo_live_h"),
        "v_demo_02": ("v_demo_02", "demo_slot_a", "v_demo_02", "demo_slot_s"),
        "c01": ("c01", "demoplat"),
        "c15": ("c15",),
        "v_demo_06": ("v_demo_06",),
        "v_demo_13": ("v_demo_13", "demo_game_g"),
        "v_demo_08": ("v_demo_08", "DemoVendor", "v_demo_08_sub"),
        "v_demo_11": ("v_demo_11", "demo_sports_a"),
        "v_demo_19": ("v_demo_19",),
        "v_demo_15": ("v_demo_15",),
    }
        for canon, words in vmap.items():
            if any(w in low for w in words):
                keys.add(canon)
        return keys

    def find_strict_client_record(
        self,
        vendor_chat_id: int,
        vendor_title: str,
        reply_text: str,
        orig_text: str = 
        fallback_rec: Optional[ClientQueryRecord] = None,
        max_age_sec: Optional[float] = None,
    ) -> Optional[ClientQueryRecord]:
        now = time.monotonic()
        accts = [
            a.lower()
            for a in (
                self.extract_accounts(orig_text or "")
                or self.extract_accounts(reply_text or "")
                or []
            )
        ]
        vkeys = self._extract_vendor_keys_from_text(
            " ".join(x for x in (orig_text or  vendor_title or  reply_text or "") if x)
        )
        _r_chat = next(
            (rt for rt in (getattr(self, "routes", None) or []) if getattr(rt, "vendor_chat_id", None) == vendor_chat_id),
            None,
        )
        if _r_chat is not None:
            for _attr in ("canonical", "display", "vendor_chat_title"):
                _val = getattr(_r_chat, _attr)
                if _val:
                    vkeys.add(str(_val).lower())
                    vkeys |= self._extract_vendor_keys_from_text(str(_val))
            if getattr(_r_chat, "canonical"):
                vkeys.add(str(_r_chat.canonical).lower().rsplit("_", 1)[0])

        all_recs = []
        for _, recs in (getattr(self, "client_records", {}) or {}).items():
            for r in (recs or []):
                if max_age_sec is not None and (now - getattr(r, "created_at", now)) > max_age_sec:
                    continue
                all_recs.append(r)

        def _strict_is_cw(rec_obj: Optional[ClientQueryRecord]) -> bool:
            if rec_obj is None:
                return False
            if getattr(rec_obj, "is_coworker", False):
                return True
            return bool(
                self.is_coworker(
                    getattr(rec_obj, "sender_id", None),
                    getattr(rec_obj, "sender_username", None),
                )
            )

        if accts:
            acct_set = set(accts)
            exact = []
            partial = []
            for r in all_recs:
                if _strict_is_cw(r):
                    continue
                r_accts = {str(a).lower() for a in (getattr(r, "accounts", None) or []) if a}
                raw_low = (getattr(r, "raw_text") or "").lower()
                if not ((r_accts & acct_set) or any(a in raw_low for a in acct_set)):
                    continue
                r_vendors = {str(v).lower() for v in (getattr(r, "matched_vendors", None) or []) if v}
                r_bases = {v.rsplit("_", 1)[0] for v in r_vendors if v}
                r_vkeys = r_vendors | r_bases | self._extract_vendor_keys_from_text(raw_low)
                vkeys_bases = {k.rsplit("_", 1)[0] for k in vkeys if k}
                all_vkeys = vkeys | vkeys_bases
                _route_vbase = str(getattr(_r_chat, "canonical") or "").lower().rsplit("_", 1)[0] if _r_chat is not None else ""
                _rec_vbases = {v.rsplit("_", 1)[0] for v in r_vendors if v}
                if _route_vbase and _rec_vbases and (_route_vbase not in _rec_vbases):
                    continue
                exact.append(r) if (all_vkeys and (r_vkeys & all_vkeys)) else (partial.append(r) if not all_vkeys else None)
            if exact:
                return max(exact, key=lambda r: getattr(r, "created_at", 0.0))
            if partial:
                return max(partial, key=lambda r: getattr(r, "created_at", 0.0))
            return None

        if fallback_rec is not None and not _strict_is_cw(fallback_rec):
            return fallback_rec
        return None
    def format_reply_for_client(
        self,
        vendor_chat_id: int,
        vendor_chat_title: str,
        raw_vendor_reply: str,
        rec: Optional[ClientQueryRecord],
        orig_text: str = 
    ) -> Optional[str]:
        ignore, cleaned = self.filter_vendor_reply(raw_vendor_reply)
        if ignore or not cleaned:
            return None

        title = vendor_chat_title or ""
        if "VendorG-DemoVendor" in title or "DEMO05" in title:
            _anchor = "经确认，上述玩家帐号于【街机游戏】中未发现异常投注行为"
            if _anchor in cleaned:
                cleaned = f"{_anchor}。"

        route_by_chat = next((r for r in (getattr(self, "routes", None) or []) if getattr(r, "vendor_chat_id", None) == vendor_chat_id), None)

        lines = [ln.rstrip() for ln in cleaned.splitlines()]
        while lines and lines[-1].strip().upper() == "v_demo_19":
            lines.pop()
        cleaned = "\n".join(lines).strip()
        if not cleaned:
            return None

        tag = ""
        if route_by_chat and (getattr(route_by_chat, "display") or getattr(route_by_chat, "canonical")):
            tag = (route_by_chat.display or route_by_chat.canonical).strip()
        elif rec and getattr(rec, "matched_vendors", None):
            v0 = str(rec.matched_vendors[0]).strip()
            r_match = next((r for r in (getattr(self, "routes", None) or []) if getattr(r, "canonical") == v0), None)
            tag = ((getattr(r_match, "display") if r_match else "") or v0).strip()

        _cv = self.find_vendors_in_text(getattr(rec, "raw_text") or "") if (rec and hasattr(self, "find_vendors_in_text")) else []
        _tv = self.find_vendors_in_text(f"{title} {tag}") if hasattr(self, "find_vendors_in_text") else []
        _mv_pick = next((v for v in _cv if any(k and k.lower() in f"{title} {tag}".lower() for k in (getattr(v, "canonical"), getattr(v, "display")))), None) or (_tv[0] if _tv else (_cv[0] if _cv else None))
        _mv_name = ((getattr(_mv_pick, "display") or getattr(_mv_pick, "canonical")).strip()) if _mv_pick else tag
        multi_vendor = bool((rec and len(getattr(rec, "matched_vendors", None) or []) > 1) or len(_cv) > 1)
        if _mv_name and _mv_name.upper() != "v_demo_19" and multi_vendor:
            last_line = cleaned.splitlines()[-1].strip() if cleaned.splitlines() else ""
            if last_line != _mv_name and _mv_name not in cleaned:
                cleaned = f"{cleaned}\n{_mv_name}"

        return cleaned
    def match_client_record(
        self,
        vendor_chat_id: int,
        vendor_title: str,
        reply_text: str,
        orig_text: str = 
        fallback_rec: Optional[ClientQueryRecord] = None,
        max_age_sec: Optional[float] = 1800.0,
    ) -> Optional[ClientQueryRecord]:
        now = time.monotonic()
        candidates = []
        for _, recs in (getattr(self, "client_records", {}) or {}).items():
            for r in (recs or []):
                if max_age_sec is not None and (now - getattr(r, "created_at", now)) > max_age_sec:
                    continue
                candidates.append(r)

        if "DEMO-Group" in (vendor_title or "") and any(k in (vendor_title or "") for k in ("v_demo_19", "v_demo_11", "v_demo_20")):
            orig_raw = orig_text or ""
            orig_vkeys = self._extract_vendor_keys_from_text(orig_raw)
            if not orig_vkeys:
                return None
            orig_accs = [a.lower() for a in (self.extract_accounts(orig_raw) or [])]
            if not orig_accs:
                return None
            orig_bases = {x.rsplit("_", 1)[0] for x in orig_vkeys}
            all_orig_vkeys = orig_vkeys | orig_bases
            acc_set = set(orig_accs)
            for rec in reversed(candidates):
                if getattr(rec, "is_coworker", False) or self.is_coworker(
                    getattr(rec, "sender_id", None),
                    getattr(rec, "sender_username", None),
                ):
                    continue
                rec_accs = {str(a).lower() for a in (getattr(rec, "accounts", None) or []) if a}
                raw_low = (getattr(rec, "raw_text") or "").lower()
                if not ((rec_accs & acc_set) or any(a in raw_low for a in acc_set)):
                    continue
                rec_v = {str(v).lower() for v in (getattr(rec, "matched_vendors", None) or []) if v}
                rec_vkeys = rec_v | {x.rsplit("_", 1)[0] for x in rec_v} | self._extract_vendor_keys_from_text(raw_low)
                if rec_vkeys & all_orig_vkeys:
                    return rec
            return None

        reply_accs = [a.lower() for a in (self.extract_accounts(reply_text or "") or [])]
        vkeys = self._extract_vendor_keys_from_text(
            " ".join(x for x in (orig_text or  vendor_title or  reply_text or "") if x)
        )
        route_by_chat = next(
            (r for r in (getattr(self, "routes", None) or []) if getattr(r, "vendor_chat_id", None) == vendor_chat_id),
            None,
        )
        if route_by_chat is not None:
            for attr in ("canonical", "display", "vendor_chat_title"):
                val = getattr(route_by_chat, attr)
                if val:
                    vkeys.add(str(val).lower())
            if getattr(route_by_chat, "canonical"):
                vkeys.add(str(route_by_chat.canonical).lower().rsplit("_", 1)[0])

        def _vendor_ok(rec_obj: ClientQueryRecord) -> bool:
            if not vkeys:
                return True
            rec_v = {str(v).lower() for v in (getattr(rec_obj, "matched_vendors", None) or []) if v}
            raw_low = (getattr(rec_obj, "raw_text") or "").lower()
            rec_vkeys = rec_v | {x.rsplit("_", 1)[0] for x in rec_v} | self._extract_vendor_keys_from_text(raw_low)
            exp_bases = {x.rsplit("_", 1)[0] for x in vkeys}
            return bool((rec_vkeys & vkeys) or (rec_vkeys & exp_bases))

        def _is_cw(rec_obj: Optional[ClientQueryRecord]) -> bool:
            if rec_obj is None:
                return False
            if getattr(rec_obj, "is_coworker", False):
                return True
            return bool(
                self.is_coworker(
                    getattr(rec_obj, "sender_id", None),
                    getattr(rec_obj, "sender_username", None),
                )
            )

        if reply_accs:
            acc_set = set(reply_accs)
            for rec in reversed(candidates):
                if _is_cw(rec):
                    continue
                rec_accs = {str(a).lower() for a in (getattr(rec, "accounts", None) or []) if a}
                raw_low = (getattr(rec, "raw_text") or "").lower()
                if not ((rec_accs & acc_set) or any(a in raw_low for a in acc_set)):
                    continue
                if _vendor_ok(rec):
                    return rec
            if fallback_rec is not None and not _is_cw(fallback_rec):
                fb_accs = {str(a).lower() for a in (getattr(fallback_rec, "accounts", None) or []) if a}
                if (fb_accs & acc_set) and _vendor_ok(fallback_rec):
                    return fallback_rec
            if not vkeys:
                for rec in reversed(candidates):
                    if _is_cw(rec):
                        continue
                    rec_accs = {str(a).lower() for a in (getattr(rec, "accounts", None) or []) if a}
                    raw_low = (getattr(rec, "raw_text") or "").lower()
                    if (rec_accs & acc_set) or any(a in raw_low for a in acc_set):
                        return rec
                if fallback_rec is not None and not _is_cw(fallback_rec):
                    fb_accs = {str(a).lower() for a in (getattr(fallback_rec, "accounts", None) or []) if a}
                    if fb_accs & acc_set:
                        return fallback_rec
            return None

        if fallback_rec is not None and not _is_cw(fallback_rec):
            return fallback_rec


        return None


# === KEEP_DAYS_AND_NORMAL_LINE ===
_DAYS_TOKEN_RE = re.compile(r"(?:\d{1,3}\s*天|近\s*\d{1,3}\s*天)")

def _line_has_days_and_normal(text: str) -> bool:
    s = (text or "").strip()
    if not s:
        return False
    return bool(_DAYS_TOKEN_RE.search(s)) and ("正常" in s)

def _extract_days_normal_line(raw_text: str) -> str:
    txt = (raw_text or "").strip()
    if not txt:
        return ""
    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
    # 优先找同一行同时包含“天数”和“正常”的行
    for ln in lines:
        if _line_has_days_and_normal(ln):
            return ln
    # 其次找含天数的行 + 含“正常”的行组合（如“查询时间：3  天”与“咨询问题：是否正常”）
    day_line = ""
    normal_line = ""
    for ln in lines:
        if not day_line and _DAYS_TOKEN_RE.search(ln):
            day_line = ln
        if not normal_line and "正常" in ln:
            normal_line = ln
    if day_line and normal_line:
        return f"{day_line} | {normal_line}" if day_line != normal_line else day_line
    return day_line
