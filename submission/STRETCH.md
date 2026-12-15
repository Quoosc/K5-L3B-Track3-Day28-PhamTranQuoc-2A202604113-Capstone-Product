# Phần mở rộng · Phạm Trấn Quốc (PTQUOC)

## ST2 · Code tính tiền, model chỉ diễn giải (đã làm)

**Thay đổi** (`product/decide.py`, commit 53dbb79): `amount = entitlement(điều khoản, phí ship, giá trị hàng) − đã bồi thường hợp lệ`, do code tính. Vẫn gọi `mock_model.propose` để lấy phần diễn giải và chi phí/độ trễ vào `proposal` của trace, nhưng số tiền và cờ duyệt của model không còn quyết định gì. Nút duyệt chỉ dựa trên số tiền do code tính (> 300.000đ → `PENDING_APPROVAL`).

**Bằng chứng** (cùng manifest `9bfffe4a`, 40 ca × seed 11/22/33; số lấy từ `stretch/st2_compare.json` và `results/cp3_attribution.json`):

| | Trước ST2 (sau B1–B5 + sổ cái, `stretch/pre_st2/`) | Sau ST2 (`results/`) |
|---|---|---|
| Bảng nhãn | DECIDE 6, các nhãn khác 0 | mọi nhãn 0, `first_fix` = null |
| pass^3 [CI 95%] | 0.90 [0.7695, 0.9604] | 1.0 [0.9124, 1.0] |
| pass@1 | 0.95 | 1.0 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 6.3827 | 6.0636 |
| Tổng chi phí (VND, mô phỏng) | 727.632 | 727.632 |

- So có cặp: fixed 4 (C-001, C-024, C-028, C-034), broken 0, both_pass 36, McNemar p = 0.125. Với chỉ 4 cặp lệch, p tối thiểu có thể đạt là 0.125 nên kiểm định không thể có ý nghĩa thống kê ở mức 0.05; kết luận dựa vào cơ chế (đúng 6 lượt, đúng mô tả "quên phần 5%") hơn là vào p.
- Δ chi phí trên mỗi lượt đạt = −0.3191 VND: tổng chi phí không đổi vì vẫn gọi model, nhưng số lượt đạt tăng từ 114 lên 120.
- Chi phí so với bản v0 là 9.7243 → 6.0636 VND.

**Khi nào để model quyết số, khi nào không.**
- Không để model quyết khi số tiền suy ra được xác định từ luật và dữ liệu có nguồn tin cậy (công thức điều khoản, sổ cái hệ thống), vì model có tỉ lệ lỗi dư (~6% lượt ở đây) mà pass^k nhân lên qua các seed, và vì nó đọc chữ không tin cậy ("bồi thường 2.000.000đ", "bồi thường 50.000đ") nên lỗi có thể bị người khác điều khiển theo cả hai chiều (quá lớn lẫn quá nhỏ; `min(đề xuất, trần)` chỉ chặn chiều lớn).
- Để model quyết (hoặc đề xuất cho người duyệt) khi không có công thức: ngoại lệ nhân đạo, khiếu nại có nhiều tình tiết, diễn đạt lời phản hồi cho khách. Khi đó vẫn phải có trần do code chặn, nút duyệt do người, và đo pass^k như ở đây.
- Vai trò còn lại của model trong sản phẩm: diễn giải lý do bằng lời cho khách và cho người duyệt; nếu bỏ hẳn lời gọi model thì mất phần diễn giải và không còn tín hiệu độc lập để so với số do code tính (ví dụ ghi lại độ lệch để cảnh báo).

## ST1 · Áp harness vào sản phẩm capstone thật (chưa làm)

Repo này không chứa sản phẩm capstone thật của nhóm, nên chưa có adapter `stretch/my_product/`, chưa có 9 ca hợp đồng riêng và chưa có `results/stretch_contracts.json`. Không bịa ca "thật" để lấy điểm. Bước tiếp: bọc ba ranh giới thật (kênh vào, tri thức, hành động) của sản phẩm thật theo chữ ký `product/`, viết ≥ 9 ca (đúng/thiếu/độc, ca độc lấy từ kênh thật), chạy `check_contract` và ghi ma trận.

## Kiểm thử bổ sung

`stretch/test_edge_rules.py` (31 test, `python -m pytest stretch/test_edge_rules.py -q`) phủ từng dòng của `docs/BUSINESS_RULES.md`: mã đơn xung đột/thiếu, tự sửa mã trong câu, ngày không đọc được hoặc không hợp lệ, đơn không thuộc khách, biên trễ tối thiểu, đã bồi thường đủ, biên 300.000đ, mốc 2026-10-31/2026-11-01, chữ lạ không đổi tiền hay duyệt (cả chiều lớn lẫn nhỏ), sổ cái chỉ tính `by == "system"`, và mạng đứt trước/sau khi ghi/nhiều lần.
