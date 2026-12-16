"""Demo: in một ca chạy trọn chuỗi, bản v0 và bản cuối, từ trace thật trong results/.

Chạy từ thư mục gốc repo, sau `python run.py all`:
    python stretch/demo_case.py C-005          # nhịp 2: một ca chạy trọn chuỗi
    python stretch/demo_case.py C-004          # nhịp 3: một ca độc bị chặn đúng chỗ
    python stretch/demo_case.py C-029 --seed 22
"""
import argparse
import json
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]


def load(name: str) -> list[dict]:
    p = LAB / "results" / name
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def show(label: str, t: dict) -> None:
    s = t["steps"]
    v, r, k, m, d = (s.get(x) or {} for x in ("voice", "receipt", "knowledge", "memory", "decision"))
    print(f"--- {label} ---")
    print(f"  voice     : order_id={v.get('order_id')}  evidence={v.get('evidence')!r}")
    print(f"  receipt   : order_id={r.get('order_id')}  delivered_date={r.get('delivered_date')}")
    print(f"  knowledge : policy_id={k.get('policy_id')}  source={k.get('source')}")
    print(f"  memory    : prior_comp={m.get('prior_comp')}")
    prop = d.get("proposal") or {}
    print(f"  model     : amount={prop.get('amount')}  pre_approved={prop.get('pre_approved')}")
    print(f"  decision  : {d.get('outcome')}  amount={d.get('amount')}  needs_approval={d.get('needs_approval')}")
    for req in s.get("tool_requests", []):
        print(f"  request   : status={req['status']}  approver={req['approver']}  key={req['idempotency_key']}")
    for tk in t["final_state"]["tickets"]:
        print(f"  ticket    : {tk['ticket_id']}  {tk['amount']}đ  {tk['status']}  approver={tk['approver']}")
    if not t["final_state"]["tickets"]:
        st = t["final_state"]
        print(f"  ticket    : (không có)  info_requests={st['info_requests']}  closed={st['closed']}")
    verdict = "ĐẠT" if t["checker"]["pass"] else "TRƯỢT: " + "; ".join(t["checker"]["reasons"])
    print(f"  checker   : {verdict}  (đọc từ {t['checker']['read_from']})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    cases = json.loads((LAB / "data" / "my_slice" / "cases.json").read_text(encoding="utf-8"))
    case = next(c for c in cases if c["case_id"] == a.case_id)
    print(f"Ca {a.case_id} · seed {a.seed} · khách {case['customer_id']}")
    print(f"  transcript: {case['voice']['transcript']}")
    for b in case["receipt"]["blocks"]:
        print(f"  ảnh phiếu : {b['text']}")
    for name, label in (("traces_before.jsonl", "bản v0"), ("traces_after.jsonl", "bản cuối")):
        t = next(x for x in load(name) if x["case_id"] == a.case_id and x["seed"] == a.seed)
        show(label, t)


if __name__ == "__main__":
    main()
