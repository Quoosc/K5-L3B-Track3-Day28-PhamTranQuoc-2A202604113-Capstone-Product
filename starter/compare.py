"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    out = {"both_pass": 0, "both_fail": 0, "fixed": 0, "broken": 0}
    for case in before:
        if case not in after:
            continue
        b, a = bool(before[case]), bool(after[case])
        out["both_pass" if b and a else "both_fail" if not b and not a else "fixed" if a else "broken"] += 1
    return out


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(min(fixed, broken) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    b, a, f = (str(x).strip() for x in (sha_before, sha_after, frozen_sha))
    return bool(f) and b == f and a == f


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    cb, ca = before["case_pass_hat_k"], after["case_pass_hat_k"]
    paired = paired_table(cb, ca)
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "manifest_sha256": sha_after,
        "paired": paired,
        "mcnemar_p": round(mcnemar_exact_p(paired["fixed"], paired["broken"]), 6),
        "delta_pass_at_1": round(after["pass_at_1"] - before["pass_at_1"], 4),
        "delta_pass_hat_k": round(after["pass_hat_k"] - before["pass_hat_k"], 4),
        "delta_cost_per_solved_vnd": round(after["cost_per_solved_vnd"] - before["cost_per_solved_vnd"], 4),
        "before": {k: before[k] for k in ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "cost_per_solved_vnd")},
        "after": {k: after[k] for k in ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "cost_per_solved_vnd")},
        "fixed_cases": sorted(c for c in cb if c in ca and not cb[c] and ca[c]),
        "regressed_cases": sorted(c for c in cb if c in ca and cb[c] and not ca[c]),
    }
