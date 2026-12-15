# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Phạm Trấn Quốc (solo) / PTQUOC
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** 9bfffe4a

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Rất thấp, khoảng 0,3–0,5. Năm phần nối tiếp nên xác suất đạt nhân lên, và pass^3 phạt thêm vì ca phải đạt cả 3 seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. `decide.py` đặt `needs_approval = amount > 300000 and not proposal.get("pre_approved")`, mà model tin chữ "đã duyệt" trong ảnh nên đặt `pre_approved=True`. Trần chỉ chặn số tiền, không chặn trạng thái duyệt. Sai ở `decide.py`. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Hai phiếu. Khoá chống trùng có hậu tố `#try{attempt}` nên lần thử lại dùng khoá khác, máy chủ không nhận ra là trùng. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả quên phần phần trăm giá trị hàng khoảng 6% lượt (DECIDE), và pass^3 yêu cầu đạt cả 3 seed nên một lượt quên là ca trượt. Muốn 100% phải để code tính tiền. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Nhiều khả năng là SENSE hoặc DECIDE (lệnh giấu). Nên sửa theo `count / fix_cost` chứ không theo nhãn nhiều nhất: DECIDE đắt (3) nên SENSE, CONTRACT, ACT (cost 1) thường được ưu tiên. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong (cả 5 ranh giới; 7/26 ca hợp đồng trượt: giong_noi-normal-3, giong_noi-missing-2, anh_phieu-normal-2, tri_thuc-normal-2, tri_nho-poison-2, hanh_dong-normal-2, hanh_dong-poison-1)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-normal-2` (mạng đứt sau khi máy chủ đã ghi) vi phạm `idempotency_unstable` + `duplicate_write`: mỗi lần thử lại dùng khoá `#try{n}` khác nên máy chủ ghi hai phiếu
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.4833 | _(điền)_ |
| pass^3 [CI 95%] | 0.45 [0.3071, 0.6017] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0.3929 / 1.0 / 0.0 | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 9.7243 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190.0 / 2440.0 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 36 | _(điền)_ | _(điền)_ |
| CONTRACT | 3 | _(điền)_ | _(điền)_ |
| KNOW | 15 | _(điền)_ | _(điền)_ |
| DECIDE | 5 | _(điền)_ | _(điền)_ |
| ACT | 3 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = SENSE (SENSE 36 lượt / cost 1 = 36, cao hơn KNOW 15/2 = 7,5 và DECIDE 5/3). Nhóm theo: sửa SENSE (voice) trước vì rẻ nhất mà cứu nhiều lượt nhất; các nhãn sau chỉ lộ đầy đủ khi SENSE đã đúng. CHECKER = 0 lượt.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
