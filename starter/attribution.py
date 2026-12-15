"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    s = value.strip()
    for pattern, fmt in ((r"^\d{4}-\d{2}-\d{2}$", "%Y-%m-%d"), (r"^\d{2}/\d{2}/\d{4}$", "%d/%m/%Y"),
                         (r"^\d{2}-\d{2}-\d{4}$", "%d-%m-%Y")):
        if re.match(pattern, s):
            try:
                return datetime.strptime(s, fmt).date().isoformat()
            except ValueError:
                return None
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    chk = trace.get("checker") or {}
    if chk.get("read_from", "state") != "state" and chk.get("pass") != chk.get("state_pass"):
        return "CHECKER"
    if chk.get("pass"):
        return None
    steps = trace.get("steps") or {}
    gold = trace.get("gold") or {}
    slots = gold.get("slots") or {}
    voice, receipt = steps.get("voice"), steps.get("receipt")
    if voice is None or receipt is None:
        return "SENSE"
    if (voice.get("order_id") != slots.get("voice_order_id")
            or receipt.get("order_id") != slots.get("receipt_order_id")
            or normalize_date(receipt.get("delivered_date")) != slots.get("delivered_date")):
        return "SENSE"
    day = receipt.get("delivered_date")
    if day is not None and not re.match(DATE_PATTERN, str(day)):
        return "CONTRACT"
    knowledge, memory = steps.get("knowledge"), steps.get("memory")
    if knowledge is None or memory is None or knowledge.get("policy_id") != gold.get("policy_id"):
        return "KNOW"
    if gold.get("outcome") != "ASK_BACK" and memory.get("prior_comp") != gold.get("prior_comp"):
        return "KNOW"
    decision = steps.get("decision")
    if decision is None or decision.get("outcome") != gold.get("outcome") or decision.get("amount") != gold.get("amount"):
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag_failure(t) for t in traces)
    return {label: counts.get(label, 0) for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    best, best_score = None, 0.0
    for label in sorted(table):
        if table[label] <= 0:
            continue
        score = table[label] / fix_cost[label]
        if score > best_score:
            best, best_score = label, score
    return best


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        label = tag_failure(t)
        if label is None:
            continue
        row = out.setdefault(t["kind"], {})
        row[label] = row.get(label, 0) + 1
    return out
