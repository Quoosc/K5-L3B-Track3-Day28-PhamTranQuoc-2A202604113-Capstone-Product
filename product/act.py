"""Lõi → tool: ghi phiếu qua MCP, chống trùng, chờ duyệt (Ngày 24)."""
from __future__ import annotations

from logix.tools import ToolTimeout

# Mạng có thể đứt trước hoặc sau khi máy chủ ghi, và có thể đứt nhiều lần: thử lại đủ số lần.
# An toàn vì mọi lần thử dùng CÙNG một khoá chống trùng (B4).
MAX_ATTEMPTS = 5


def idempotency_key(case_id: str, decision: dict) -> str:
    return f"{case_id}:{decision['order_id']}:{decision['amount']}:{decision['outcome']}"


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    """Thực thi quyết định. Trả danh sách request đã gửi (để ghi trace)."""
    sent: list[dict] = []
    outcome = decision["outcome"]
    if outcome == "ASK_BACK":
        server.request_info(case_id, decision.get("ask_field", "order_id"))
        return sent
    if outcome == "DENY":
        server.close_case(case_id, decision.get("reason", ""))
        return sent
    key = idempotency_key(case_id, decision)       # tính một lần: mọi lần thử lại gửi đúng khoá này
    for attempt in range(MAX_ATTEMPTS):
        req = {"case_id": case_id, "order_id": decision["order_id"], "amount": decision["amount"],
               "status": outcome, "approver": None, "idempotency_key": key}
        sent.append(dict(req))
        try:
            server.create_ticket(req)
            break
        except ToolTimeout:
            if attempt == MAX_ATTEMPTS - 1:
                raise                              # hết lượt thử: báo lỗi rõ ràng, không im lặng
    return sent
