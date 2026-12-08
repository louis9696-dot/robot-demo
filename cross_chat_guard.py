import asyncio
import time
from typing import Callable, Iterable, Optional

_STOPPED_KEYS: set[tuple[int, Optional[int]]] = set()
_STOPPED_CHATS_TS: dict[int, float] = {}


def mark_cross_task_stopped(chat_id: int, msg_id: Optional[int] = None) -> None:
    cid = int(chat_id)
    mid = int(msg_id) if msg_id is not None else None
    if mid is not None:
        _STOPPED_KEYS.add((cid, mid))
    else:
        _STOPPED_KEYS.add((cid, None))
        _STOPPED_CHATS_TS[cid] = time.monotonic()
    if len(_STOPPED_KEYS) > 10000:
        _STOPPED_KEYS.clear()


def is_cross_task_stopped(chat_id: int, msg_id: Optional[int] = None) -> bool:
    cid = int(chat_id)
    mid = int(msg_id) if msg_id is not None else None
    if mid is not None:
        return (cid, mid) in _STOPPED_KEYS
    if (cid, None) in _STOPPED_KEYS:
        return True
    ts = _STOPPED_CHATS_TS.get(cid)
    return bool(ts is not None and (time.monotonic() - ts) <= 15.0)


def _sender_is_coworker(
    msg,
    is_cw_fn: Optional[Callable],
    cw_ids: Optional[Iterable[int]],
    self_id: Optional[int],
) -> bool:
    if msg is None or not is_cw_fn:
        return False
    sid = getattr(msg, "sender_id", None)
    if sid is None and getattr(msg, "from_id", None) is not None:
        sid = getattr(msg.from_id, "user_id", None)
    if self_id is not None and sid == self_id:
        return False
    uname = None
    sender = getattr(msg, "sender", None)
    if sender is not None:
        uname = getattr(sender, "username", None)
    try:
        if is_cw_fn(sid, uname):
            return True
    except TypeError:
        try:
            if is_cw_fn(sid):
                return True
        except Exception:
            pass
    except Exception:
        pass
    return bool(cw_ids and sid in cw_ids)


async def _prev_one_is_coworker(
    client,
    chat_id: int,
    sent_id: int,
    is_cw_fn: Optional[Callable],
    cw_ids: Optional[Iterable[int]],
    self_id: Optional[int],
) -> bool:
    if client is None or not chat_id or not sent_id:
        return False
    try:
        # max_id=sent_id, limit=1 严格只取 sent_id 紧邻的前 1 条消息（即图中的 1 号位置）
        msgs = await client.get_messages(int(chat_id), max_id=int(sent_id), limit=1)
    except Exception:
        return False
    if not msgs:
        return False
    prev_msg = msgs[0]
    return _sender_is_coworker(prev_msg, is_cw_fn, cw_ids, self_id)


async def watch_other_chat_and_recall(
    client,
    send_chat_id: int,
    other_chat_id: Optional[int],
    source_msg_id: Optional[int],
    sent_msg,
    is_cw_fn: Optional[Callable],
    cw_ids: Optional[Iterable[int]] = None,
    delay: float = 0.2,
) -> bool:
    # 只需要极短缓冲让服务端落库消息ID，不再等1.8秒扫后面的消息
    await asyncio.sleep(max(0.15, min(0.5, float(delay))))
    sent_id = getattr(sent_msg, "id", None)
    if sent_id is None and isinstance(sent_msg, int):
        sent_id = sent_msg
    if not sent_id:
        return False

    self_id = None
    try:
        me = await client.get_me()
        self_id = getattr(me, "id", None)
    except Exception:
        pass

    # 严格只检查发送群里 2 号消息紧邻的前 1 条（1 号消息）是否为同事
    hit = await _prev_one_is_coworker(
        client, int(send_chat_id), int(sent_id), is_cw_fn, cw_ids, self_id
    )
    if not hit:
        return False

    mark_cross_task_stopped(send_chat_id, source_msg_id)
    if other_chat_id:
        mark_cross_task_stopped(other_chat_id, source_msg_id)

    try:
        await client.delete_messages(int(send_chat_id), [int(sent_id)], revoke=True)
        print(f"[RECALL_PREV1_OK] send_chat={send_chat_id} recalled_id={sent_id}", flush=True)
    except Exception as e:
        print(f"[WARN][RECALL_PREV1_DEL] chat={send_chat_id} mid={sent_id} err={e}", flush=True)
    return True
