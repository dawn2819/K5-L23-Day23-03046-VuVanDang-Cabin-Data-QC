# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603093
- **Họ và tên:** Bùi Thảo Linh
- **Tên nhóm:** vtv24h (`L2A`)

## Phần việc và bằng chứng

1. **Hoàn thiện kiểm tra phần OMS Bài 1, 2, 4 trong `src/kiem_cabin.py`:**
   - **`todo6_bai2_mat_na(L)` (Bài 2, mặt nạ dây an toàn):**
     - Kiểm tra `thieu_mat_na` khi `person` có `belt=fastened` nhưng ghế đó chưa có mặt nạ `part=diagonal` (loại trừ trường hợp cả hai vai bị che hoặc mặt nạ nằm đúng trong bbox nhưng lệch nhãn `seat` để tránh trùng với quy tắc nâng cao).
     - Vẽ polygon `segmentation` ra mặt nạ nhị phân bằng `PIL.ImageDraw.polygon` và `numpy` để bắt `mat_na_phu_tay` (cổ tay pose 10/11 `Visible` nằm trong mặt nạ `diagonal`) và `mat_na_trung` (hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn).
   - **`todo7_bai4_pose(L)` (Bài 4, Human Pose 17 điểm):**
     - Kiểm tra `thieu_pose` (person không có skeleton trong `pose_points.csv`), `pose_occ_out` (điểm vừa `occluded=1` vừa `outside=1`), `pose_thieu_scope` (< 6 điểm `Visible` khi còn mốc đầu 1–5 mà thiếu `UNCERTAIN_SCOPE`), và `pose_dao_lr` (trái/phải tính theo ảnh: kiểm `x(7) < x(6)` ở vai và `x(13) < x(12)` ở háng, không cờ cổ tay 10/11 khi khoanh tay).
   - **`tuychon_oms_nang_cao(L)` (+2,5 điểm):**
     - Bổ sung `seat_theo_hong` (trung điểm háng pose 12–13 đối chiếu với vùng ghế `so_do_ghe.json`), `belt_khong_can_cu` (`belt=fastened` khi cả hai vai 6, 7 không `Visible`), `ghe_tre_lech` (`person` nằm trong bbox `child_seat` nhưng khác `seat`), và `ghe_tre_khong_tre` (ứng viên mức `thap` cho `child_seat` không có `child` cùng ghế và không có người trong box).
2. **Kiểm chứng trên lô luyện `luyen/CAB-L01` và unit test:**
   - Chạy `python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` và `python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`:
     - Toàn bộ lỗi bắt buộc phần OMS đạt **100% recall** (`mask_phu_tay: 1/1`, `pose_dao_lr: 1/1`, `pose_thieu_scope: 1/1`, `that_day_khong_mask: 1/1`, `thieu_thuoc_tinh: 1/1`, `tre_ghe_lai: 1/1`, `trung_ghe: 1/1`) và **0 cờ nhầm** ở phần bắt buộc (precision bắt buộc toàn script **100,0%**).
     - Toàn bộ lỗi điểm cộng phần OMS đạt **100% recall** (`belt_doan: 1/1`, `seat_theo_dau: 1/1`, `thieu_tre: 1/1`), không cờ nhầm ca ngoại lệ khoanh tay (`CAB-L01-024`) hay bị che chân vẫn thấy dây (`CAB-L01-027`).
   - Bổ sung `OmsChecksTest` vào `tests/test_qc.py`; chạy `python -m unittest tests/test_qc.py` đạt 14/14 tests ở phần OMS và **17/17 tests pass** sau khi ghép đầy đủ vào `main`.
3. **Mở ảnh bằng `src/xem.py`, đối chiếu `ket-qua/issue_list.csv` và tổng hợp Ô 4 (`report/team/group_report.md`):**
   - Chạy `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` (51 cờ trước khi ghép nhánh DMS của Hải; **69 cờ** sau khi ghép đủ 3 phần trên `main`, trong đó phần OMS giữ nguyên **20 cờ**: **10 cờ mức `cao`**, 5 `tb`, 5 `thap`).
   - Dùng `src/xem.py oms lo/CAB-B01 <image_id>` mở và lưu ảnh đối chiếu vào `ket-qua/issue/oms_*.png`, xác nhận toàn bộ **10/10 cờ OMS mức `cao`** (`I-041`–`I-050`), toàn bộ **10 cờ OMS nâng cao** (`I-051`–`I-054` lỗi thật, `I-055`–`I-058` ghế trẻ em trống hợp lệ) và các mẫu đối chứng ngoài cờ (`I-059` khoanh tay, `I-060` `UNCERTAIN_SCOPE`, `I-061` bế trẻ, `I-062` 5 ảnh OMS sạch).
   - Điền Ô 4 và quyết định lô (**Rework**) trong `report/team/group_report.md`, đồng bộ cùng Đằng và Hải theo số liệu cuối **69 cờ** của `ket-qua/report_CAB-B01.csv` và dẫn đủ mã issue.

## Điều rút ra

1. **Phân biệt lỗi gốc `seat_theo_hong` / `belt_khong_can_cu` với `thieu_mat_na`:**
   - Khi viết `todo6_bai2_mat_na`, nếu chỉ kiểm tra đơn thuần "có `belt=fastened` nhưng không có mặt nạ `diagonal` cùng `seat`" sẽ cờ nhầm `thieu_mat_na` cho hai tình huống thực chất là lỗi khác: (a) người ngồi lệch sang ghế bên cạnh nên mặt nạ `diagonal` nằm đúng trên thân người nhưng gán `seat` khác (`CAB-L01` ảnh 3 `ann=19`; `CAB-B01` ảnh 38 `ann=246` — `I-053`), và (b) người bị hộp đen che kín phần ngực nên không thể vẽ mặt nạ dây và lỗi thật là đoán `belt=fastened` (`CAB-L01` ảnh 13 `ann=73`; `CAB-B01` ảnh 33 `ann=219` — `I-052`). Bổ sung điều kiện loại trừ hai trường hợp này giúp giữ 100% precision phần bắt buộc mà vẫn bắt trọn `thieu_mat_na` thật (`CAB-B01` ảnh 17 `ann=117` — `I-044`).
2. **Cờ mức thấp cần người mở ảnh chốt kết luận:**
   - Quy tắc `ghe_tre_khong_tre` sinh 5 cờ ở `lo/CAB-B01`, trong đó 4 ca (`I-055`–`I-058`: ảnh 10, 18, 37, 39) là ghế trẻ em trống hoàn toàn hợp lệ, nhưng riêng ảnh 36 (`I-054`, `ann=237`) khi mở ảnh mới thấy rõ có trẻ ngồi trong ghế nhưng bị bỏ sót hoàn toàn cả nhãn `person` lẫn pose. Đây là minh họa rõ cho nguyên tắc "báo cáo là câu hỏi, mở ảnh mới quyết".
