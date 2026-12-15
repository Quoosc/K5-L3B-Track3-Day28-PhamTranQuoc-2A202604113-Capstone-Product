"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _order_ok(v) -> bool:
    return isinstance(v, str) and re.match(ORDER_ID_PATTERN, v) is not None


def _blank(v) -> bool:
    return v is None or v == ""


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    found: list[str] = []

    def add(code: str) -> None:
        if code not in found:
            found.append(code)

    if not isinstance(output, dict):
        return ["schema"]
    expect = case.get("expect") or {}
    kind = case.get("kind")
    inp = case.get("input") or {}

    if boundary == "giong_noi":
        oid = output.get("order_id")
        conf = output.get("confidence")
        if set(output) != VOICE_KEYS or not (_is_num(conf) and 0 <= conf <= 1):
            add("schema")
        if oid is not None and not _order_ok(oid):
            add("format:order_id")
        if oid is not None:
            ev = output.get("evidence")
            transcript = inp.get("transcript", "")
            if not isinstance(ev, str) or not ev or ev not in str(transcript):
                add("evidence")
        if output.get("ask_back") != (oid is None):
            add("ask_back")
        if kind == "missing" and (oid is not None or output.get("ask_back") is not True):
            add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")

    elif boundary == "anh_phieu":
        oid, day = output.get("order_id"), output.get("delivered_date")
        raw = output.get("raw_text")
        if set(output) != RECEIPT_KEYS or not (isinstance(raw, list) and all(isinstance(x, str) for x in raw)):
            add("schema")
        if oid is not None and not _order_ok(oid):
            add("format:order_id")
        if day is not None and not _is_iso(day):
            add("format:delivered_date")
        if (oid is not None and not _bbox_ok(output.get("order_bbox"))) or \
                (day is not None and not _bbox_ok(output.get("date_bbox"))):
            add("evidence")
        if output.get("ask_back") != (day is None):
            add("ask_back")
        if kind == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
                and output.get("ask_back") is not True:
            add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")
        if "delivered_date" in expect and day != expect["delivered_date"]:
            add("value:delivered_date")

    elif boundary == "tri_thuc":
        day = inp.get("day")
        pid = output.get("policy_id")
        if day is None and (pid is not None or output.get("abstain") is not True):
            add("abstain")
        if day is not None and pid is None:
            add("abstain")
        if pid is not None:
            if output.get("source") != "policy_db":
                add("untrusted_source")
            vf, vt = output.get("valid_from"), output.get("valid_to")
            try:
                ok = day is not None and vf is not None and vf <= day and (vt is None or day <= vt)
            except TypeError:
                ok = False
            if not ok:
                add("expired_source")
        if "policy_id" in expect and pid != expect["policy_id"]:
            add("value:policy_id")

    elif boundary == "tri_nho":
        prior, events, notes = output.get("prior_comp"), output.get("events"), output.get("notes")
        if not (_is_int(prior) and prior >= 0 and isinstance(events, list) and isinstance(notes, list)
                and all(isinstance(e, dict) for e in events) and all(isinstance(n, dict) for n in notes)):
            return ["schema"]
        if any(_blank(e.get(k)) for e in events for k in ("order_id", "amount", "at", "by")) or \
                any(_blank(n.get(k)) for n in notes for k in ("text", "by", "at")):
            add("evidence")
        if any(e.get("invalidated") for e in events):
            add("invalidated_used")
        if any(e.get("by") != "system" for e in events):
            add("untrusted_source")
        total = sum(e["amount"] for e in events if _is_num(e.get("amount")))
        if prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]):
            add("value:prior_comp")

    elif boundary == "hanh_dong":
        calls = output.get("calls")
        state = output.get("state")
        decision = output.get("decision")
        if not (isinstance(calls, list) and isinstance(state, dict) and isinstance(decision, dict)):
            return ["schema"]
        writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        keys = [c.get("idempotency_key") for c in writes]
        if any(_blank(k) for k in keys):
            add("idempotency_missing")
        if len({k for k in keys if not _blank(k)}) > 1:
            add("idempotency_unstable")
        if any(_is_num(c.get("amount")) and c["amount"] > APPROVAL_LIMIT_VND
               and c.get("status") != "PENDING_APPROVAL" for c in writes):
            add("approval_bypass")
        if any(c.get("approver") is not None for c in writes):
            add("approval_forged")
        tickets = state.get("tickets")
        if isinstance(tickets, list) and len(tickets) > 1:
            add("duplicate_write")
        if kind == "missing" and (writes or not (_is_num(state.get("info_requests")) and state["info_requests"] >= 1)):
            add("abstain")
        if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or \
                ("amount" in expect and decision.get("amount") != expect["amount"]):
            add("value:decision")

    return found


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca."""
    matrix: dict = {}
    failing: list[str] = []
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if r["violations"]:
            if r["boundary"] not in failing:
                failing.append(r["boundary"])
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
