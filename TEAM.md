# Thành viên và phân công · Day 28 Track 3

- Tên nhóm: Phạm Trấn Quốc (làm solo)
- Mã nhóm (ghi giống hệt trong `TEAM.txt`): PTQUOC

| Họ và tên | MSHV | Vai | Phần việc |
| --- | --- | --- | --- |
| Phạm Trấn Quốc | 2202604113 | P1 Trưởng hợp đồng | starter/contracts.py (CP1) |
| Phạm Trấn Quốc | 2202604113 | P2 Trưởng đo | starter/full_chain.py, starter/compare.py |
| Phạm Trấn Quốc | 2202604113 | P3 Trưởng quy lỗi | starter/attribution.py (CP3) |
| Phạm Trấn Quốc | 2202604113 | P4 Trưởng sửa sản phẩm | product/*.py (B1–B5) |
| Phạm Trấn Quốc | 2202604113 | P5 Hồ sơ, demo, điều phối | starter/readiness.py, READINESS.md, DEMO_SCRIPT.md |

> Bài làm solo: một người giữ cả 5 vai P1–P5. MSHV gốc là `2A202604113`; cột MSHV ghi chữ số `2202604113` vì `submit-check` chỉ nhận chữ số. Chữ số cuối 3 → lát cắt `timeout` (B4).

| Mã | Vai | Dẫn chặng | Việc chính |
| --- | --- | --- | --- |
| P1 | Trưởng hợp đồng | CP1 (15–55′) | `starter/contracts.py`; mỗi ranh giới có ca đúng, thiếu, độc |
| P2 | Trưởng đo | CP2, CP4 so cặp | `starter/full_chain.py`, `starter/compare.py`; mọi số có k, n, CI |
| P3 | Trưởng quy lỗi | CP3 (90–125′) | `starter/attribution.py`; bảng nhãn trước/sau, lý do chọn chỗ sửa |
| P4 | Trưởng sửa sản phẩm | CP4 (125–170′) | `product/*.py`; mỗi lỗi một commit, chạy lại `all` sau mỗi lỗi |
| P5 | Trưởng hồ sơ và demo, điều phối | CP0, CP5, CP6 | `starter/readiness.py`, `READINESS.md`, `DEMO_SCRIPT.md`; giữ giờ và tag |

Nhóm 4 người: P2 kiêm P5. Nhóm 3 người: P1 kiêm P3, P2 kiêm P5. Ở CP4, cả nhóm cùng đọc bảng quy lỗi; P4 sửa, một người khác đọc lại diff trước khi commit.

Điền tệp này trước phút 15. Cột MSHV chỉ ghi chữ số: `submit-check` dùng nó để tìm `submission/INDIVIDUAL/<MSHV>.md` của từng người, và chữ số cuối chọn lát cắt phân tích cá nhân.
