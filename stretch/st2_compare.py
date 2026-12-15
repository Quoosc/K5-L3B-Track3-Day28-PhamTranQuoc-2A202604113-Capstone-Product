"""ST2: so có cặp trước/sau khi để CODE tính số tiền (model chỉ diễn giải).

Chạy từ thư mục gốc repo: python stretch/st2_compare.py
Đọc stretch/pre_st2/ (bản sao lúc đã sửa B1–B5 + memory, chưa ST2) và results/ (bản cuối).
"""
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from starter.compare import compare_runs  # noqa: E402
from starter.full_chain import summarize_runs  # noqa: E402


def load(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def main() -> None:
    before = load(LAB / "stretch" / "pre_st2" / "traces_after.jsonl")
    after = load(LAB / "results" / "traces_after.jsonl")
    sha = json.loads((LAB / "results" / "run_status.json").read_text(encoding="utf-8"))["manifest_sha256"]
    sb, sa = summarize_runs(before), summarize_runs(after)
    out = compare_runs(sb, sa, sha, sha, sha)
    out["summary_before_st2"], out["summary_after_st2"] = sb, sa
    (LAB / "stretch" / "st2_compare.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("paired", "mcnemar_p", "delta_pass_hat_k", "delta_cost_per_solved_vnd")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
