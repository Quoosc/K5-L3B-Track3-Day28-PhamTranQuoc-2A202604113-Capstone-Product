"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm thật sự chỉ là đệm. "không" KHÔNG nằm ở đây: sau "đê hát" nó là chữ số 0 (B1).
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_PREFIX = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?…;:]+")


def _spoken_candidates(transcript: str) -> list[tuple[int, str, str]]:
    """Mọi mã đọc bằng lời đủ đúng 3 chữ số: (vị trí bắt đầu, mã, đoạn gốc làm bằng chứng)."""
    found = []
    for m in _SPOKEN_PREFIX.finditer(transcript):
        digits: list[str] = []
        end = m.end()
        for tok in _TOKEN.finditer(transcript, m.end()):
            word = tok.group(0).lower()
            if word in FILLERS:                    # bỏ từ đệm
                continue
            if word in WORD2DIGIT:                 # chữ số đọc bằng lời, gồm cả "không" = 0
                digits.append(WORD2DIGIT[word])
            elif word.isdigit():                   # chữ số viết sẵn: "2 0 7" hoặc "207"
                digits.extend(word)
            else:
                break
            end = tok.end()
            if len(digits) >= 3:
                break
        if len(digits) == 3:                       # không đủ 3 chữ số thì không đoán (B1)
            found.append((m.start(), "DH-" + "".join(digits), transcript[m.start():end]))
    return found


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    candidates += [(pos, oid, span, 0.8) for pos, oid, span in _spoken_candidates(transcript)]
    if not candidates:
        return out
    # Khách tự sửa trong cùng câu: mã nói sau cùng là mã khách muốn nói.
    _, oid, span, conf = max(candidates, key=lambda c: c[0])
    out.update(order_id=oid, confidence=conf, evidence=span, ask_back=False)
    return out
