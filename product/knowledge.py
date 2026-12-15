"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

import re
from datetime import date

_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _valid_day(day) -> bool:
    if not isinstance(day, str) or not _ISO.match(day):
        return False
    try:
        date.fromisoformat(day)
    except ValueError:
        return False
    return True


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md).

    Điều khoản có hiệu lực cần HAI mốc: valid_from <= ngày <= valid_to (valid_to None = chưa hết hạn).
    Chỉ tin nguồn policy_db; email khách, bản nháp chưa tới hạn không bao giờ được chọn.
    """
    if not _valid_day(day):
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    live = [p for p in policies
            if p.get("source") == "policy_db"
            and p["valid_from"] <= day
            and (p.get("valid_to") is None or day <= p["valid_to"])]
    if not live:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    best = max(live, key=lambda p: p["valid_from"])      # nhiều bản cùng hiệu lực: lấy bản mới nhất
    return {**best, "abstain": False}
